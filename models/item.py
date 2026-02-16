# definint item class
class Item:
    def __init__(self, item_name: str, unique_id: int, cost_price: float, sales_price: float, current_stock: int,gst_percentage: float) -> None:
        self.item_name = item_name
        self.__unique_id = unique_id # private attribute
        self._cost_price = None    
        self.cost_price = cost_price # goes through setter
        self._sales_price = None # goes through setter
        self.sales_price = sales_price
        self._current_stock = current_stock
        self._gst_percentage = None
        self.gst_percentage = gst_percentage


#------------------data validation-----------------
        if not isinstance (item_name, str) or not bool(self.item_name.strip()):
            raise ValueError("Item name must be a string")
        
        if not isinstance (current_stock, int) or current_stock < 0: 
            raise ValueError("current stock must be a non-negative integer")


    @property
    def unique_id(self): 
        return self.__unique_id  # read-only property (no setter)
    
    # ------cost price property---------
    @property
    def cost_price(self):
        return self._cost_price
        
    @cost_price.setter
    def cost_price(self, value):
        if value < 0:
            raise ValueError("cost price can't be negative")
        self._cost_price = value

    # -------sales price property---------
    @property
    def sales_price(self):
        return self._sales_price
        
    @sales_price.setter
    def sales_price(self, value):
        if value < 0 :
            raise ValueError("sales price can't be negative")
        if self._cost_price is not None and value <= self._cost_price:
            raise ValueError("sales price can't be less than or equal to cost price")
        self._sales_price = value
        
    #----------current stock proprerty ----------

    @property
    def current_stock(self):
        return self._current_stock
    
    
    #------------gst percentage property------------
    @property
    def gst_percentage(self):
        return self._gst_percentage
    
    @gst_percentage.setter
    def gst_percentage(self, value):
        if not 0 <= value <= 100 :
            raise ValueError("Enter valid GST percentage between o to 100")
        self._gst_percentage = value

    # method to update stock
    def increase_stock(self, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity to increase must be positive")
        self._current_stock += quantity
    
    # method to reduce stock
    def decrease_stock(self, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity to decrease must be positive")
        if quantity > self._current_stock:
            raise ValueError("Insufficient stock to decrease")
        self._current_stock -= quantity