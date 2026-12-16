@echo off
setlocal

for /f "tokens=2 delims=/" %%N in ('kubectl get nodes -o name') do (
    call :configureNode %%N
    if errorlevel 1 exit /b 1
)

kubectl rollout restart daemonset/kube-proxy -n kube-system
if errorlevel 1 exit /b 1
kubectl rollout status daemonset/kube-proxy -n kube-system --timeout=180s
if errorlevel 1 exit /b 1

kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
if errorlevel 1 exit /b 1
kubectl patch deployment metrics-server -n kube-system --type=json -p "[{\"op\":\"add\",\"path\":\"/spec/template/spec/containers/0/args/-\",\"value\":\"--kubelet-insecure-tls\"}]"
if errorlevel 1 exit /b 1
kubectl create -f teastore-clusterip.yaml
if errorlevel 1 exit /b 1
exit /b 0

for /f "tokens=1,2" %%A in ('kubectl get deployments -A -o custom-columns^=NS:.metadata.namespace^,NAME:.metadata.name --no-headers') do (
    kubectl autoscale deployment %%B -n %%A --cpu-percent=50 --min=1 --max=1
    if errorlevel 1 exit /b 1
)



:configureNode
set "NODE_NAME=%~1"
set "NODE_IPS="
for /f "tokens=1,2 delims=," %%A in ('docker inspect %NODE_NAME% --format "{{.NetworkSettings.Networks.kind.IPAddress}},{{.NetworkSettings.Networks.kind.GlobalIPv6Address}}"') do (
    set "NODE_IPS=%%A"
    if not "%%B"=="" set "NODE_IPS=%%A,%%B"
)
for /f "tokens=2 delims=/" %%N in ('kubectl get nodes -o name') do (
    docker update --cpus=2 --memory=3g --memory-swap=4g %%N
    if errorlevel 1 exit /b 1
)
if not defined NODE_IPS (
    echo Failed to discover Docker IP addresses for %NODE_NAME%.
    exit /b 1
)

docker exec %NODE_NAME% grep -F -q -- "--node-ip=%NODE_IPS%" /var/lib/kubelet/kubeadm-flags.env
if errorlevel 1 (
    docker exec %NODE_NAME% sed -i "s|--node-ip=[^ ]*|--node-ip=%NODE_IPS%|" /var/lib/kubelet/kubeadm-flags.env
    if errorlevel 1 (
        echo Failed to update kubelet node-ip on %NODE_NAME%.
        exit /b 1
    )
    docker exec %NODE_NAME% grep -F -q -- "--node-ip=%NODE_IPS%" /var/lib/kubelet/kubeadm-flags.env
    if errorlevel 1 (
        echo Failed to verify kubelet node-ip on %NODE_NAME%.
        exit /b 1
    )
    docker exec %NODE_NAME% systemctl restart kubelet
    if errorlevel 1 exit /b 1
    kubectl wait --for=condition=Ready node/%NODE_NAME% --timeout=120s
    if errorlevel 1 exit /b 1
)
echo %NODE_NAME% uses node IPs %NODE_IPS%.
exit /b 0
