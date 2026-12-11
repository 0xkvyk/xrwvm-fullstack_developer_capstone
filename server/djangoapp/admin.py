# from django.contrib import admin
# from .models import related models


# Register your models here.

# CarModelInline class

# CarModelAdmin class

# CarMakeAdmin class with CarModelInline

# Register models here


# Car make and model administration
from django.contrib import admin
from .models import CarMake, CarModel


class CarModelInline(admin.StackedInline):
    model = CarModel
    extra = 2


class CarMakeAdmin(admin.ModelAdmin):
    inlines = [CarModelInline]
    list_display = ('name', 'description')
    search_fields = ['name']


class CarModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'car_make', 'type', 'year', 'dealer_id')
    list_filter = ['type', 'year', 'car_make']
    search_fields = ['name', 'car_make__name']


if not admin.site.is_registered(CarMake):
    admin.site.register(CarMake, CarMakeAdmin)

if not admin.site.is_registered(CarModel):
    admin.site.register(CarModel, CarModelAdmin)
