from django.db import models
from django.core.files import File
from . import choices
import os
from . import pdf_upload
from django.conf import settings

class Item(models.Model):
    title = models.CharField(
        verbose_name='Наименование товара',
        max_length=255,
    )
    date_of_posting = models.DateField(
        verbose_name='Дата помещения товара на склад',
    )
    OKPO_IIN = models.CharField(
        verbose_name='лицо, поместившего товар ОКПО, ИНН',
        max_length=255,
    )
    id_item_declaration = models.CharField(
        verbose_name='Справочный № ДТ (груз.сопр документ)',
        max_length=255,
    )
    item_declaration_out = models.CharField(
        verbose_name='Справочный № декларации (при завершении)',
        max_length=255,
        null=True,
        blank=True
    )
    unit = models.CharField(
        verbose_name='Единица измерения (шт., кг и др.)',
        max_length=255,
        choices=choices.unit,
    )
    item_count = models.IntegerField(verbose_name="Кол-во товара", null=True, blank=True)
    storage_date = models.DateField(
        verbose_name='Дата окончания хранения на таможенном складе',
        null=True,
        blank=True
    )
    stock_release = models.DateField(
        verbose_name='Дата и время выдачи товаров со склада',
        null = True,
        blank = True
    )
    stock_balance = models.IntegerField(
        verbose_name='Остаток товаров на складе'
    )
    status = models.CharField(
        verbose_name='Статус товара',
        max_length=50,
        choices=choices.item_status,
        default='На складе'
    )
    accepted = models.CharField(
        verbose_name='Принял',
        max_length=50,
        choices=choices.accepted,
        default='Имашев К.К',
        null=True,
        blank=True
    )
    passed = models.CharField(
        verbose_name='Сдал',
        max_length=50,
        choices=choices.accepted,
        null=True,
        blank=True
    )

    pdf_field = models.FileField(upload_to='item/', null=True, blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        logo_path = os.path.join(settings.BASE_DIR, 'staticfiles', 'logo.png')  # Adjust path as needed
        print(f"Logo path: {logo_path}, Exists: {os.path.exists(logo_path)}")  # Debug logo path

        try:
            pdf_filename = pdf_upload.save_pdf(
                data={
                    "id": f"{self.id}",
                    "date_in": f"{self.date_of_posting}",
                    "person_info": f"{self.OKPO_IIN}",
                    "declaration_in": f"{self.id_item_declaration}",
                    "product_name": f"{self.title}",
                    "unit": f"{self.unit}",
                    # "item_count": f"{str(self.item_count) + f"{self.unit}" or ''}",
                    "item_count": f"{str(self.item_count) or ''}",
                    "date_end": f"{self.storage_date or ''}",
                    "declaration_out": f"{self.item_declaration_out or ''}",
                    "date_out": f"{self.stock_release or ''}",
                    "balance": f"{self.stock_balance}",
                    "note": "Без замечаний",
                    "accepted": f"{self.accepted or ''}",
                    "passed": f"{self.passed or ''}"
                },
                filename=f"item_{self.id}.pdf",
                logo_path=logo_path
            )

            if pdf_filename and os.path.exists(pdf_filename):
                with open(pdf_filename, 'rb') as pdf_file:
                    self.pdf_field.save(pdf_filename, File(pdf_file), save=False)
                os.remove(pdf_filename)
                print(f"PDF saved to pdf_field: {self.pdf_field.url}")  # Debug PDF save
            else:
                print(f"PDF generation failed; skipping PDF save. Logo path: {logo_path}, Exists: {os.path.exists(logo_path)}")
        except Exception as e:
            print(f"Error generating PDF: {e}")

        super().save(*args, **kwargs)

    def __str__(self):
        return f"№ {str(self.id)}"

    class Meta:
        verbose_name = 'Товара'
        verbose_name_plural = 'Товары на складе'
        ordering = ['id']