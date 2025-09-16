from django.urls import path
from . import views
app_name='accounts'
urlpatterns = [
    #path('',views.login_page,name="login_page"),
    path('', views.LoginUser.as_view(), name="LoginUser"),
]
