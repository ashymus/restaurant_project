from django.shortcuts import render, HttpResponse, redirect,get_object_or_404
from .models import Product, Contact_Query
from django.core.paginator import Paginator
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Product
from .cart import Cart
from .models import Order, OrderItem



# Create your views here.
def home(request):
    product_infor = Product.objects.all()
    print(product_infor)
    return render(request, 'restaApp/home.html', {'product_infor':product_infor})
    #return HttpResponse('This is the home page')

def findproduct(request):
    if request.method == 'POST':
        x = request.POST.get('prod_search')
        mydata = Product.objects.filter(Q(product_name__icontains = x) | Q(product_category__icontains = x) | Q(product_id__icontains = x))
        
        if mydata:
            return render(request, 'restaApp/home.html', {'product_infor':mydata})
        else:
            return render(request, 'restaApp/home.html', {'warning': 'no record found'})
@login_required(login_url='loginuser')
def products(request):
    my_product_infor = Product.objects.all()
    paginator = Paginator(my_product_infor, 3)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, 'restaApp/product.html',{'page_obj':page_obj})

def contact(request):
    if request.method == "GET":
        return render(request, 'restaApp/contact.html')
    else:
        a = request.POST.get('name')
        b = request.POST.get('email')
        c = request.POST.get('message')

        new_data = Contact_Query(
            name=a,
            email=b,
            message=c
        )
        new_data.save()
        return render(request, 'restaApp/contact.html', {'x':"message successfully sent"})
    
def loginuser(request):
    if request.method == "GET":
        return render(request, 'restaApp/loginuser.html', {"form":AuthenticationForm()})
    else:
        a = request.POST.get('username')
        b = request.POST.get('password')
        user = authenticate(request, username=a, password=b)
        if user is None:
            return render(request, 'restaApp/loginuser.html', {'form': AuthenticationForm(), 'error':"invalid credentials"})
        else:
            login(request, user)
            return redirect('home')
    
def signupuser(request):
    if request.method == "GET":
        return render(request, 'restaApp/signupuser.html', {"form":UserCreationForm()})
    else:
        a = request.POST.get('username')
        b = request.POST.get('password1')
        c = request.POST.get('password2')

        if b == c:
            if(User.objects.filter(username = a)):
                 return render(request, 'restaApp/signupuser.html', {"form":UserCreationForm(), "error": "Username already exist, use a different username"})
            else:
                user = User.objects.create_user(username=a, password=b)
                user.save()
                login(request, user)
                return redirect('home')
        else:
             return render(request, 'restaApp/signupuser.html', {"form":UserCreationForm(), "error": "password mismatch try again"})


def logoutuser(request):
    if request.method == "GET":
        logout(request)
        return redirect('home')
    
def aboutus(request):
    return render(request, 'restaApp/aboutus.html')


#cart
def add_to_cart(request, pk):

    cart = Cart(request)

    cart.add(pk)

    return redirect("cart")


def remove_from_cart(request, pk):

    cart = Cart(request)

    cart.remove(pk)

    return redirect("cart")


def decrease_quantity(request, pk):

    cart = Cart(request)

    cart.decrease(pk)

    return redirect("cart")


def cart_view(request):

    cart = Cart(request)

    items, total = cart.get_items()

    return render(request, "restaApp/cart.html", {
        "items": items,
        "total": total
    })



@login_required(login_url='loginuser')
def checkout(request):
    cart = Cart(request)
    items, total = cart.get_items()

    if not items:
        return redirect('cart')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'cod')

        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            total=total,
            status='pending'
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item['food'],
                product_name=item['food'].product_name,
                price=item['food'].price,
                quantity=item['qty'],
            )

        # clear the cart
        request.session['cart'] = {}
        request.session.modified = True

        return redirect('order_detail', pk=order.pk)

    return render(request, 'restaApp/checkout.html', {
        'items': items,
        'total': total,
    })


@login_required(login_url='loginuser')
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'restaApp/order.html', {'orders': orders})


@login_required(login_url='loginuser')
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'restaApp/order_detail.html', {'order': order})


@login_required(login_url='loginuser')
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)

    if order.status == 'pending':
        order.status = 'cancelled'
        order.save()

    return redirect('order_detail', pk=order.pk)