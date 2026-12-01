from food.models import Product

class Cart():
    def __init__(self, request):
        
        self.session = request.session
       
        # Get the current session key if it exists
        cart = self.session.get('session_key')
       
        # If the user is new, no session key!  Create one!
        if 'session_key' not in request.session:
            	# creates empty dict 
            cart = self.session['session_key'] = {}
       
        # Make sure cart is available on all pages of site
        self.cart = cart

    def add(self, product, quantity):
        product_id = str(product.id)
        next_quantity = int(self.cart.get(product_id, 0)) + int(quantity)
        if not 1 <= next_quantity <= 99:
            raise ValueError('Cart quantity must be between 1 and 99.')
        self.cart[product_id] = next_quantity
        self.session.modified = True

    def __len__(self): #return len in the context py file.
        return sum(int(quantity) for quantity in self.cart.values())
    
    def get_prods(self):
        # Get ids from cart
        product_ids = self.cart.keys() # everything is dict, so keys implemented
        # Use ids to lookup products in database model
        products = Product.objects.filter(id__in=product_ids) # __in is a lookup expression in ORM 


        # Return those looked up products
        return products
    
    def get_quants(self):
        quantities = self.cart #call it & return the quantites
        return quantities
    
    def update(self, product, quantity): #coming from the views post
        product_id = str(product)  #{'4':3}
        product_qty = int(quantity) #Converts product ID to string and quantity to int for consistent storage
        
        # Get cart
        ourcart = self.cart
        # Update Dictionary/cart
        ourcart[product_id] = product_qty #call ourcart and pass what we want to update in[]


        self.session.modified = True
        thing = self.cart #Marks the session as modified and returns the updated cart.
        return thing

    def delete(self, product):
        product_id = str(product) #{'4':3,'2':1}
        #delete from dic/cart
        if product_id in self.cart: #Removes the product from the cart if it exists.
            del self.cart[product_id]
       
        self.session.modified = True    

    def cart_total(self): # self: Refers to the current cart instance.
        # Get product IDS
        #if cart has {'4': 2, '5': 1}, then product_ids = ['4', '5']
        product_ids = self.cart.keys()
        # lookup those keys in our products database model , where IDs match those in product_ids
       # in → is a Django ORM lookup that means "check if the value is in this list".
        products = Product.objects.filter(id__in=product_ids)
        # Get quantities, {'4':3}
        quantities = self.cart
        # Start counting at 0
        total = 0
       
        for key, value in quantities.items():
            #Loops through all cart items.
            # key: the product ID (string)
            # value: the quantity of that product in the cart
            
            # Convert key string into so we can do math
            key = int(key) #convert string to a int
            for product in products:
                if product.id == key:
                    if product.is_sale:
                       # total = total + (400 * 2) = total + 800
                        total = total + (product.sale_price * value)
                    else:
                        total = total + (product.price * value)

        return total
