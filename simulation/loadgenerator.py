from random import randint

from locust import HttpUser, task, between

url = "http://localhost:30080/tools.descartes.teastore.webui/"

class ClusterTestUser(HttpUser):
    wait_time = between(1,10)


    @task
    def browse(self):
        for catvisits in range(0,3):
             self.client.get("/category?category={}&page={}".format(randint(2,6),randint(1,5)))
        for itemvisits in range(0,5):
             self.client.get("/product?id={}".format(randint(7,506)))    

    @task
    def browse_and_purchase(self):
        self.client.get("/login")
        self.client.post("/loginAction", params={"username": "user"+str(randint(1,999)), "password": "password" + str(randint(1,999))})
        item_in_cart = False
        for catvisits in range(0,3):
            self.client.get("/category?category={}&page={}".format(randint(2,6),randint(1,5)))
        for itemvisits in range(0,5):
            random_item = randint(7,506)
            self.client.get("/product?id={}".format(random_item))
            if(randint(0,1)==1):
                self.client.post("/cartAction", params={"addToCart": "", "productid": str(random_item)})
                item_in_cart = True
        if(item_in_cart):
            self.client.get("/cart")
            self.client.post("/cartAction",
                params={
                    "firstname": "user"+str(randint(1,999)),
                    "lastname": "User",
                    "adress1": "Road"+str(randint(1,999)),
                    "adress2": "City"+str(randint(1,999)),
                    "cardtype": "Card"+str(randint(1,999)),
                    "cardnumber": "123123123",
                    "expirydate": "12/3456",
                    "confirm": "Confirm",
                })
        self.client.post("/loginAction", params={"logout": ""})

    @task
    def login_logout(self):
        self.client.get("/login")
        self.client.post("/loginAction", params={"username": "user"+str(randint(1,999)), "password": "password" + str(randint(1,999))})
        self.client.post("/loginAction", params={"logout": ""})
