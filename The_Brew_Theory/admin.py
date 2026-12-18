from django.contrib import admin
from .models import Category, MenuItem

admin.site.register(Category)
admin.site.register(MenuItem)


from .models import (
    Category,
    MenuItem,
    Order,
    OrderItem
)


class OrderItemInline(admin.TabularInline):

    model = OrderItem
    extra = 0
    readonly_fields = (
        'item_name',
        'price',
        'quantity'
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'order_number',
        'customer_name',
        'phone',
        'order_type',
        'total_amount',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
        'order_type',
        'created_at'
    )

    search_fields = (
        'customer_name',
        'phone',
        'order_number'
    )

    list_editable = ('status',)

    inlines = [OrderItemInline]

    readonly_fields = (
        'order_number',
        'created_at'
    )
