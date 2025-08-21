from django.contrib import admin
from django.http import HttpResponseRedirect
from . import models

@admin.register(models.Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'date_of_posting', 'OKPO_IIN', 'id_item_declaration', 'unit', 'storage_date', 'stock_release', 'stock_balance', 'status']
    search_fields = ['title', 'OKPO_IIN', 'id_item_declaration']
    list_filter = ['status', 'unit', 'date_of_posting']

    def response_add(self, request, obj, post_url_continue=None):
        """Редирект после создания нового объекта"""
        if obj.pdf_field:
            print(f"Redirecting after ADD to: {obj.pdf_field.url}")
            return HttpResponseRedirect(obj.pdf_field.url)
        return super().response_add(request, obj, post_url_continue)

    def response_change(self, request, obj):
        """Редирект после изменения существующего объекта"""
        if obj.pdf_field:
            print(f"Redirecting after CHANGE to: {obj.pdf_field.url}")
            return HttpResponseRedirect(obj.pdf_field.url)
        return super().response_change(request, obj)