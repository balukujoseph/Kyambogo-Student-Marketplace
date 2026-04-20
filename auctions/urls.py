from django.urls import path

from . import views

urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("index", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create_listing, name="create"), # The "Sell" link
    path("product/<int:product_id>", views.product_details, name="details"),
    path("category/<str:category_name>", views.category_view, name="category"),
    path("listing/<int:product_id>", views.product_details, name="listing"),
    path("dashboard/sold/<int:product_id>", views.mark_as_sold, name="mark_as_sold"),
    path("dashboard/delete/<int:product_id>", views.delete_listing, name="delete_listing"),
    path("dashboard", views.seller_dashboard, name="dashboard"),
    path("upgrade/", views.upgrade_account, name="upgrade_account"),
    path("process-payment/", views.process_payment, name="process_payment"),
    path("category/<str:category_name>", views.category_view, name="category_view"),
]
