from django.db import models
from datetime import date
from dateutil.relativedelta import relativedelta
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal



class Item(models.Model):
    CATEGORY_CHOICES = [
        ('Printer', 'Printer'),
        ('Biometrics', 'Biometrics'),
        ('Turnstile', 'Turnstile'),
        ('Service Unit', 'Service Unit'),
    ]

    STATUS_CHOICES = [
        ('Warranty', 'Warranty'),
        ('Expired', 'Expired'),
        ('Borrow', 'Borrowed'),
        ('Returned', 'Returned'),
    ]

    COMPANY_CHOICES = [
        ('2GO Group Inc','2GO Group Inc'),
        ('A.C Garcia Palm Oil Mill Corp.','A.C Garcia Palm Oil Mill Corp.'),
        ('ADELLE GRACE','ADELLE GRACE'),
        ('AGRI-BIO Philippines', 'AGRI-BIO Philippines'),
        ('AIM Global','AIM Global'),
        ('Alliance in Motion Global','Alliance in Motion Global'),
        ('AMWSLAI', 'AMWSLAI'),
        ('ARB Demo Unit','ARB Demo Unit'),
        ('ARB Logography', 'ARB Logography'),
        ('ARB Technical Asset', 'ARB Technical Asset'),
        ('Bacoor','Bacoor'),
        ('Benzar','Benzar'),
        ('Brgy. Norte Ugong', 'Brgy. Norte Ugong'),
        ('CABARRUS','CABARRUS'),
        ('Career Express','Career Express'),
        ('Cavite State University','Cavite State University'),
        ('COAST GUARD','COAST GUARD'),
        ('CRISTORA','CRISTORA'),
        ('DAR AL ULOOM','DAR AL ULOOM'),
        ('DIGIFLASH','DIGIFLASH'),
        ('Diversify (HGS)','Diversify (HGS)'),
        ('Doris General Merch.','Doris General Merch.'),
        ('Dynacrest','Dynacrest'),
        ('Easytrip', 'Easytrip'),
        ('ELID','ELID'),
        ('EMS','EMS'),
        ('Enshored-Cebu','Enshored-Cebu'),
        ('Enshored-Manila','Enshored-Manila'),
        ('EPSON','EPSON'),
        ('ETIQA','ETIQA'),
        ('GEMS Training','GEMS Training'),
        ('Gil Lirios','Gil Lirios'),
        ('Global Mode Manpower Services','Global Mode Manpower Services'),
        ('Guang Ming','Guang Ming'),
        ('Holland Park Condominium Corp.','Holland Park Condominium Corp.'),
        ('IDSMED','IDSMED'),
        ('ISU-CABAGAN','ISU-CABAGAN'),
        ('ISS Facility Services Phils Inc.','ISS Facility Services Phils Inc.'),
        ('ITBS','ITBS'),
        ('JVC Security','JVC Security'),
        ('Kito-Kiko','Kito-Kiko'),
        ('Lead Educational','Lead Educational'),
        ('LGU Cainta', 'LGU Cainta'),
        ('Lyceum Laguna','Lyceum Laguna'),
        ('Magni-Point Enterprise','Magni-Point Enterprise'),
        ('Maren Banaag','Maren Banaag'),
        ('Masbate Colleges','Masbate Colleges'),
        ('Mayor AL','Mayor AL'),
        ('MESCO','MESCO'),
        ('MESLA','MESLA'),
        ('Metro Shoppers','Metro Shoppers'),
        ('Municipal Of CABAGAN Isabela','Municipal Of CABAGAN Isabela'),
        ('Municipality of Tanza','Municipality of Tanza'),
        ('ORBIX','ORBIX'),
        ('PAFCPIC','PAFCPIC'),
        ('PANRAMA','PANRAMA'),
        ('PCII-PCC','PCII-PCC'),
        ('Private Corporation', 'Private Corporation'),
        ('Provincial Government of Isabela (Capitol)', 'Provincial Government of Isabela (Capitol)'),
        ('PTCII','PTCII'),
        ('SCMC', 'SCMC'),
        ('SELEGNA','SELEGNA'),
        ('SMDC','SMDC'),
        ('Squidpay','Squidpay'),
        ('Sta. Clara','Sta. Clara'),
        ('TGP Pharma','TGP Pharma'),
        ('TIVOLI','TIVOLI'),
        ('Torres Technology','Torres Technology'),
        ('USPF','USPF'),
        ('Victoy 77','Victory 77'),
        ('PUEBLO','PUEBLO'),
        ('LASAC','LASAC'),
        ('MFR','MFR'),
        ('ORVIXS','ORVIXS'),
        ('All Cards','All Cards'),
        ('DMCI','DMCI'),
        ('Servant','Servant'),
        ('Angles Beach Club Resort Corp.','Angles Beach Club Resort Corp.'),
        ('CJ Clemente','CJ Clemente'),
        ("Army's Angel","Army's Angel"),
        ('Connell Bros','Connell Bros'),
        ('CAAP','CAAP'),
        ('Flor Ragua/Francis Ragua','Flor Ragua/Francis Ragua'),
        ('Stellar Expedient Manpower DevT. Corp.','Stellar Expedient Manpower DevT. Corp.'),
        ('DIFF SIGMA','DIFF SIGMA'),
        ('Genesis','Genesis'),
        ('Mount Carmel','Mount Carmel'),
        ('Monlimar','Monlimar'),
        ('Getwell Health System','Getwell Health System'),
        ('Bayan ng Binangonan','Bayan ng Binangonan'),
        ('ICAM','ICAM'),
        ('ABC Hotel','ABC Hotel'),
        ('Slimmers World','Slimmers World'),
        ('St. Michael Institute','St. Michael Institute'),
        ('UPHR Molino','UPHR Molino'),
        ('Watsons','Watsons'),
        ('Singapore School Manila','Singapore School Manila'),
        ('Singapore School Clark','Singapore School Clark'),
        ('Almer Corporation','Almer Corporation'),
        ('Mother Perpetua Parochial School','Mother Perpetua Parochial School'),
        ('Lipa City Colleges','Lipa City Colleges'),
        ('AVT Trading','AVT Trading'),
        ('Global EMS','Global EMS'),
        ('OOCL','OOCL'),
        ('Others','Others'),
        
    ]

    MODEL_CHOICES = [
        # Printers
        ('Pointman Nuvia N20', 'Pointman Nuvia N20'),
        ('Pointman Nuvia N30', 'Pointman Nuvia N30'),
        ('Zebra ZC300','Zebra ZC300'),
        ('Zebra ZXP Series 3', 'Zebra ZXP Series 3'),
        ('Zebra ZXP Series 7', 'Zebra ZXP Series 7'),
        ('Zebra ZXP Series 8', 'Zebra ZXP Series 8'),
        ('Zebra ZXP Series 9', 'Zebra ZXP Series 9'),
        ('Magicard Enduro Neo', 'Magicard Enduro Neo'),
        ('Magicard 300 Neo', 'Magicard 300 Neo'),
        ('Magicard Rio Pro 360', 'Magicard Rio Pro 360'),
        ('Magicard Rio Pro','Magicard Rio Pro'),
        ('Magicard 360 Neo', 'Magicard 360 Neo'),
        ('Magicard Ultima', 'Magicard Ultima'),
        ('DNP CX-D80', 'DNP CX-D80'),
    ]

    # -------------------------
    # Core Fields
    # -------------------------
    serial_number = models.CharField(max_length=100, unique=True)
    model_name = models.CharField(max_length=255, choices=MODEL_CHOICES)

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    original_category = models.CharField(
        max_length=50, blank=True, null=True,
        help_text="Preserve original category when moved to Service Unit"
    )

    purchase_date = models.DateField(default=timezone.now, null=True, blank=True)
    warranty_months = models.PositiveIntegerField(default=12)
    warranty_expiry = models.DateField(blank=True, null=True)
    date_tested = models.DateField(blank=True, null=True)
    date_delivered = models.DateField(blank=True, null=True)
    delivery_receipt_no = models.CharField(max_length=100,blank=True,
    verbose_name="Delivery Receipt No.",
    help_text="DR number for warranty certificate")

    # Technical
    print_head_no = models.CharField(max_length=100, blank=True, null=True)
    part_no = models.CharField(max_length=100, blank=True, null=True)

    dual_sided = models.CharField(
        max_length=50,
        choices=[('Single Sided', 'Single Sided'), ('Dual Sided', 'Dual Sided')],
        blank=True,
        null=True)

    company = models.CharField(max_length=255, choices=COMPANY_CHOICES, default='ARB Logography')
    remarks = models.TextField(blank=True, null=True)
    prepared_by = models.CharField(max_length=255, blank=True, null=True)

    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Warranty')

    borrow_date = models.DateField(blank=True, null=True)
    return_date = models.DateField(blank=True, null=True)


    # -------------------------
    # STATUS LOGIC
    # -------------------------
    def mark_as_returned(self):
        """
        Borrow → Returned
        Move item into Service Unit category
        Preserve original category for future use
        """
        if self.status == "Borrow":
            if not self.original_category:
                self.original_category = self.category
            self.category = "Service Unit"
            self.status = "Returned"
            self.return_date = timezone.now().date()
            self.save()

    def save(self, *args, **kwargs):
        if self.status == 'Borrow' and not self.borrow_date:
            self.borrow_date = timezone.now().date()

        # existing warranty logic
        if self.status != 'Borrow':
            if self.purchase_date and self.warranty_months:
                self.warranty_expiry = self.purchase_date + relativedelta(months=self.warranty_months)

            if self.warranty_expiry:
                if self.warranty_expiry < date.today():
                    self.status = 'Expired'
                elif self.status not in ['Returned', 'Borrow']:
                    self.status = 'Warranty'
        else:
            self.warranty_expiry = None

        super().save(*args, **kwargs)

        # -------------------------
        # Borrow state logic
        # -------------------------
        if self.status == "Borrow":
            self.warranty_expiry = None
            return super().save(*args, **kwargs)

        # -------------------------
        # Returned logic (DO NOTHING)
        # -------------------------
        if self.status == "Returned":
            return super().save(*args, **kwargs)

        # -------------------------
        # Warranty / Expired auto logic
        # -------------------------
        if self.purchase_date and self.warranty_months:
            self.warranty_expiry = self.purchase_date + relativedelta(months=self.warranty_months)

        if self.warranty_expiry:
            if self.warranty_expiry < date.today():
                self.status = 'Expired'
            else:
                self.status = 'Warranty'

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.model_name} ({self.serial_number})"

    class Meta:
        permissions = [
            ("can_view_expiry_popup", "Can view warranty expiry notifications"),
        ]

# ------------------------------
# SERVICE REPAIR MODEL
# ------------------------------
class ServiceRepair(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    COMPANY_CHOICES = [
        ('2GO Group Inc','2GO Group Inc'),
        ('A.C Garcia Palm Oil Mill Corp.','A.C Garcia Palm Oil Mill Corp.'),
        ('ADELLE GRACE','ADELLE GRACE'),
        ('AGRI-BIO Philippines', 'AGRI-BIO Philippines'),
        ('AIM Global','AIM Global'),
        ('Alliance in Motion Global','Alliance in Motion Global'),
        ('AMWSLAI', 'AMWSLAI'),
        ('ARB Demo Unit','ARB Demo Unit'),
        ('ARB Logography', 'ARB Logography'),
        ('ARB Technical Asset', 'ARB Technical Asset'),
        ('Bacoor','Bacoor'),
        ('Benzar','Benzar'),
        ('Brgy. Norte Ugong', 'Brgy. Norte Ugong'),
        ('CABARRUS','CABARRUS'),
        ('Career Express','Career Express'),
        ('Cavite State University','Cavite State University'),
        ('COAST GUARD','COAST GUARD'),
        ('CRISTORA','CRISTORA'),
        ('DAR AL ULOOM','DAR AL ULOOM'),
        ('DIGIFLASH','DIGIFLASH'),
        ('Diversify (HGS)','Diversify (HGS)'),
        ('Doris General Merch.','Doris General Merch.'),
        ('Dynacrest','Dynacrest'),
        ('Easytrip', 'Easytrip'),
        ('ELID','ELID'),
        ('EMS','EMS'),
        ('Enshored-Cebu','Enshored-Cebu'),
        ('Enshored-Manila','Enshored-Manila'),
        ('EPSON','EPSON'),
        ('ETIQA','ETIQA'),
        ('GEMS Training','GEMS Training'),
        ('Gil Lirios','Gil Lirios'),
        ('Global Mode Manpower Services','Global Mode Manpower Services'),
        ('Guang Ming','Guang Ming'),
        ('Holland Park Condominium Corp.','Holland Park Condominium Corp.'),
        ('IDSMED','IDSMED'),
        ('ISU-CABAGAN','ISU-CABAGAN'),
        ('ISS Facility Services Phils Inc.','ISS Facility Services Phils Inc.'),
        ('ITBS','ITBS'),
        ('JVC Security','JVC Security'),
        ('Kito-Kiko','Kito-Kiko'),
        ('Lead Educational','Lead Educational'),
        ('LGU Cainta', 'LGU Cainta'),
        ('Lyceum Laguna','Lyceum Laguna'),
        ('Magni-Point Enterprise','Magni-Point Enterprise'),
        ('Maren Banaag','Maren Banaag'),
        ('Masbate Colleges','Masbate Colleges'),
        ('Mayor AL','Mayor AL'),
        ('MESCO','MESCO'),
        ('MESLA','MESLA'),
        ('Metro Shoppers','Metro Shoppers'),
        ('Municipal Of CABAGAN Isabela','Municipal Of CABAGAN Isabela'),
        ('Municipality of Tanza','Municipality of Tanza'),
        ('ORBIX','ORBIX'),
        ('PAFCPIC','PAFCPIC'),
        ('PANRAMA','PANRAMA'),
        ('PCII-PCC','PCII-PCC'),
        ('Private Corporation', 'Private Corporation'),
        ('Provincial Government of Isabela (Capitol)', 'Provincial Government of Isabela (Capitol)'),
        ('PTCII','PTCII'),
        ('SCMC', 'SCMC'),
        ('SELEGNA','SELEGNA'),
        ('SMDC','SMDC'),
        ('Squidpay','Squidpay'),
        ('Sta. Clara','Sta. Clara'),
        ('TGP Pharma','TGP Pharma'),
        ('TIVOLI','TIVOLI'),
        ('Torres Technology','Torres Technology'),
        ('USPF','USPF'),
        ('Victoy 77','Victory 77'),
        ('PUEBLO','PUEBLO'),
        ('LASAC','LASAC'),
        ('MFR','MFR'),
        ('ORVIXS','ORVIXS'),
        ('All Cards','All Cards'),
        ('DMCI','DMCI'),
        ('Servant','Servant'),
        ('Angles Beach Club Resort Corp.','Angles Beach Club Resort Corp.'),
        ('CJ Clemente','CJ Clemente'),
        ("Army's Angel","Army's Angel"),
        ('Connell Bros','Connell Bros'),
        ('CAAP','CAAP'),
        ('Flor Ragua/Francis Ragua','Flor Ragua/Francis Ragua'),
        ('Stellar Expedient Manpower DevT. Corp.','Stellar Expedient Manpower DevT. Corp.'),
        ('DIFF SIGMA','DIFF SIGMA'),
        ('Genesis','Genesis'),
        ('Mount Carmel','Mount Carmel'),
        ('Monlimar','Monlimar'),
        ('Getwell Health System','Getwell Health System'),
        ('Bayan ng Binangonan','Bayan ng Binangonan'),
        ('ICAM','ICAM'),
        ('ABC Hotel','ABC Hotel'),
        ('Slimmers World','Slimmers World'),
        ('St. Michael Institute','St. Michael Institute'),
        ('UPHR Molino','UPHR Molino'),
        ('Watsons','Watsons'),
        ('Singapore School Manila','Singapore School Manila'),
        ('Singapore School Clark','Singapore School Clark'),
        ('Almer Corporation','Almer Corporation'),
        ('Mother Perpetua Parochial School','Mother Perpetua Parochial School'),
        ('Lipa City Colleges','Lipa City Colleges'),
        ('AVT Trading','AVT Trading'),
        ('Global EMS','Global EMS'),
        ('OOCL','OOCL'),
        ('Others','Others'),
    ]

    MODEL_CHOICES = [
        # Printers
        ('Pointman Nuvia N20', 'Pointman Nuvia N20'),
        ('Pointman Nuvia N30', 'Pointman Nuvia N30'),
        ('Zebra ZC300','Zebra ZC300'),
        ('Zebra ZXP Series 3', 'Zebra ZXP Series 3'),
        ('Zebra ZXP Series 7', 'Zebra ZXP Series 7'),
        ('Zebra ZXP Series 8', 'Zebra ZXP Series 8'),
        ('Zebra ZXP Series 9', 'Zebra ZXP Series 9'),
        ('Magicard Enduro Neo', 'Magicard Enduro Neo'),
        ('Magicard Rio Pro','Magicard Rio Pro'),
        ('Magicard Rio Pro 360', 'Magicard Rio Pro 360'),
        ('Magicard 300 Neo', 'Magicard 300 Neo'),
        ('Magicard 360 Neo', 'Magicard 360 Neo'),
        ('Magicard Ultima', 'Magicard Ultima'),
        ('DNP CX-D80', 'DNP CX-D80'),
        ('FARGO', 'FARGO'),
    ]

    # Unit details
    unit_model = models.CharField(max_length=255, choices=MODEL_CHOICES, verbose_name="Unit Model")
    serial_number = models.CharField(max_length=100, verbose_name="Serial Number", unique=True)
    head_no = models.CharField(max_length=100, blank=True, null=True, verbose_name="Head No.")
    
    # Company (dropdown)
    company = models.CharField(max_length=255, choices=COMPANY_CHOICES, default='ARB Logography', verbose_name="Company")
    
    # Service details
    issue_problem = models.TextField(verbose_name="Issue/Problem")
    parts_replaced = models.TextField(blank=True, null=True, verbose_name="Parts Replaced")
    action_taken = models.TextField(blank=True, null=True, verbose_name="Action Taken")
    
    # Dates
    received_date = models.DateField(default=timezone.now, verbose_name="Received Date")
    date_release = models.DateField(blank=True, null=True, verbose_name="Date Release")
    
    # Status
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending', verbose_name="Status")
    
    # Prepared by (auto-filled with logged-in user)
    prepared_by = models.CharField(max_length=255, blank=True, null=True, verbose_name="Prepared By")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.unit_model} ({self.serial_number})"

    class Meta:
        verbose_name = "Service Repair"
        verbose_name_plural = "Service Repairs"
        ordering = ['-received_date']

        
# 🔹 MULTIPLE IMAGE UPLOAD (jpg/png)
class ServiceRepairImage(models.Model):
    repair = models.ForeignKey(
        ServiceRepair, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="service_repairs/images/")

    def __str__(self):
        return f"Image for {self.repair}"


# 🔹 PDF ATTACHMENT WITH PREVIEW
class ServiceRepairFile(models.Model):
    repair = models.ForeignKey(
        ServiceRepair, on_delete=models.CASCADE, related_name="files"
    )
    file = models.FileField(upload_to="service_repairs/files/")

    def __str__(self):
        return f"File for {self.repair}"


# ------------------------------
# RMA (Return Merchandise Authorization) MODEL
# ------------------------------
class RMA(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    ]

    COMPANY_CHOICES = [
        ('2GO Group Inc','2GO Group Inc'),
        ('A.C Garcia Palm Oil Mill Corp.','A.C Garcia Palm Oil Mill Corp.'),
        ('ADELLE GRACE','ADELLE GRACE'),
        ('AGRI-BIO Philippines', 'AGRI-BIO Philippines'),
        ('AIM Global','AIM Global'),
        ('Alliance in Motion Global','Alliance in Motion Global'),
        ('AMWSLAI', 'AMWSLAI'),
        ('ARB Demo Unit','ARB Demo Unit'),
        ('ARB Logography', 'ARB Logography'),
        ('ARB Technical Asset', 'ARB Technical Asset'),
        ('Bacoor','Bacoor'),
        ('Benzar','Benzar'),
        ('Brgy. Norte Ugong', 'Brgy. Norte Ugong'),
        ('CABARRUS','CABARRUS'),
        ('Career Express','Career Express'),
        ('Cavite State University','Cavite State University'),
        ('COAST GUARD','COAST GUARD'),
        ('CRISTORA','CRISTORA'),
        ('DAR AL ULOOM','DAR AL ULOOM'),
        ('DIGIFLASH','DIGIFLASH'),
        ('Diversify (HGS)','Diversify (HGS)'),
        ('Doris General Merch.','Doris General Merch.'),
        ('Dynacrest','Dynacrest'),
        ('Easytrip', 'Easytrip'),
        ('ELID','ELID'),
        ('EMS','EMS'),
        ('Enshored-Cebu','Enshored-Cebu'),
        ('Enshored-Manila','Enshored-Manila'),
        ('EPSON','EPSON'),
        ('ETIQA','ETIQA'),
        ('GEMS Training','GEMS Training'),
        ('Gil Lirios','Gil Lirios'),
        ('Global Mode Manpower Services','Global Mode Manpower Services'),
        ('Guang Ming','Guang Ming'),
        ('Holland Park Condominium Corp.','Holland Park Condominium Corp.'),
        ('IDSMED','IDSMED'),
        ('ISU-CABAGAN','ISU-CABAGAN'),
        ('ISS Facility Services Phils Inc.','ISS Facility Services Phils Inc.'),
        ('ITBS','ITBS'),
        ('JVC Security','JVC Security'),
        ('Kito-Kiko','Kito-Kiko'),
        ('Lead Educational','Lead Educational'),
        ('LGU Cainta', 'LGU Cainta'),
        ('Lyceum Laguna','Lyceum Laguna'),
        ('Magni-Point Enterprise','Magni-Point Enterprise'),
        ('Maren Banaag','Maren Banaag'),
        ('Masbate Colleges','Masbate Colleges'),
        ('Mayor AL','Mayor AL'),
        ('MESCO','MESCO'),
        ('MESLA','MESLA'),
        ('Metro Shoppers','Metro Shoppers'),
        ('Municipal Of CABAGAN Isabela','Municipal Of CABAGAN Isabela'),
        ('Municipality of Tanza','Municipality of Tanza'),
        ('ORBIX','ORBIX'),
        ('PAFCPIC','PAFCPIC'),
        ('PANRAMA','PANRAMA'),
        ('PCII-PCC','PCII-PCC'),
        ('Private Corporation', 'Private Corporation'),
        ('Provincial Government of Isabela (Capitol)', 'Provincial Government of Isabela (Capitol)'),
        ('PTCII','PTCII'),
        ('SCMC', 'SCMC'),
        ('SELEGNA','SELEGNA'),
        ('SMDC','SMDC'),
        ('Squidpay','Squidpay'),
        ('Sta. Clara','Sta. Clara'),
        ('TGP Pharma','TGP Pharma'),
        ('TIVOLI','TIVOLI'),
        ('Torres Technology','Torres Technology'),
        ('USPF','USPF'),
        ('Victoy 77','Victory 77'),
        ('PUEBLO','PUEBLO'),
        ('LASAC','LASAC'),
        ('MFR','MFR'),
        ('ORVIXS','ORVIXS'),
        ('All Cards','All Cards'),
        ('DMCI','DMCI'),
        ('Servant','Servant'),
        ('Angles Beach Club Resort Corp.','Angles Beach Club Resort Corp.'),
        ('CJ Clemente','CJ Clemente'),
        ("Army's Angel","Army's Angel"),
        ('Connell Bros','Connell Bros'),
        ('CAAP','CAAP'),
        ('Flor Ragua/Francis Ragua','Flor Ragua/Francis Ragua'),
        ('Stellar Expedient Manpower DevT. Corp.','Stellar Expedient Manpower DevT. Corp.'),
        ('DIFF SIGMA','DIFF SIGMA'),
        ('Genesis','Genesis'),
        ('Mount Carmel','Mount Carmel'),
        ('Monlimar','Monlimar'),
        ('Getwell Health System','Getwell Health System'),
        ('Bayan ng Binangonan','Bayan ng Binangonan'),
        ('ICAM','ICAM'),
        ('ABC Hotel','ABC Hotel'),
        ('Slimmers World','Slimmers World'),
        ('St. Michael Institute','St. Michael Institute'),
        ('Watsons','Watsons'),
        ('Singapore School Manila','Singapore School Manila'),
        ('Singapore School Clark','Singapore School Clark'),
        ('Almer Corporation','Almer Corporation'),
        ('Mother Perpetua Parochial School','Mother Perpetua Parochial School'),
        ('Lipa City Colleges','Lipa City Colleges'),
        ('AVT Trading','AVT Trading'),
        ('Global EMS','Global EMS'),
        ('OOCL','OOCL'),
        ('Others','Others'),
    ]

    MODEL_CHOICES = [
        # Printers
        ('Pointman Nuvia N20', 'Pointman Nuvia N20'),
        ('Pointman Nuvia N30', 'Pointman Nuvia N30'),
        ('Zebra ZC300','Zebra ZC300'),
        ('Zebra ZXP Series 3', 'Zebra ZXP Series 3'),
        ('Zebra ZXP Series 7', 'Zebra ZXP Series 7'),
        ('Zebra ZXP Series 8', 'Zebra ZXP Series 8'),
        ('Zebra ZXP Series 9', 'Zebra ZXP Series 9'),
        ('Magicard Enduro Neo', 'Magicard Enduro Neo'),
        ('Magicard Rio Pro','Magicard Rio Pro'),
        ('Magicard Rio Pro 360', 'Magicard Rio Pro 360'),
        ('Magicard 300 Neo', 'Magicard 300 Neo'),
        ('Magicard 360 Neo', 'Magicard 360 Neo'),
        ('Magicard Ultima', 'Magicard Ultima'),
        ('DNP CX-D80', 'DNP CX-D80'),
    ]

    # RMA Information
    rma_number = models.CharField(max_length=50, blank=True, null=True, unique=True, verbose_name="RMA Number")
    customer_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="Customer Name")
    customer_contact = models.CharField(max_length=100, blank=True, null=True, verbose_name="Customer Contact")
    
    # Company (dropdown)
    company = models.CharField(max_length=255, choices=COMPANY_CHOICES, default='ARB Logography', verbose_name="Company")

    # Unit details
    unit_model = models.CharField(max_length=255, choices=MODEL_CHOICES, verbose_name="Unit Model")
    serial_number = models.CharField(max_length=100, verbose_name="Serial Number", unique=True)
    head_no = models.CharField(max_length=100, blank=True, null=True, verbose_name="Head No.")

    # Issue details
    issue_problem = models.TextField(verbose_name="Issue/Problem Description")
    parts_replaced = models.TextField(blank=True, null=True, verbose_name="Parts Replaced")
    action_taken = models.TextField(blank=True, null=True, verbose_name="Action Taken")

    # Dates
    received_date = models.DateField(default=timezone.now, verbose_name="Received Date")
    date_release = models.DateField(blank=True, null=True, verbose_name="Date Release")

    # Status
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending', verbose_name="Status")
    
    # Prepared by (auto-filled with logged-in user)
    prepared_by = models.CharField(max_length=255, blank=True, null=True, verbose_name="Prepared By")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate RMA number if not provided
        if not self.rma_number:
            from datetime import datetime
            date_str = datetime.now().strftime("%Y%m%d")
            last_rma = RMA.objects.all().order_by('id').last()
            if last_rma and last_rma.id:
                new_id = last_rma.id + 1
            else:
                new_id = 1
            self.rma_number = f"RMA-{date_str}-{new_id:04d}"
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"RMA #{self.rma_number} - {self.unit_model} ({self.serial_number})"

    class Meta:
        verbose_name = "RMA (Return Merchandise Authorization)"
        verbose_name_plural = "RMA Records"
        ordering = ['-received_date']


# 🔹 RMA IMAGE UPLOAD
class RMAImage(models.Model):
    rma = models.ForeignKey(
        RMA, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="rma/images/")

    def __str__(self):
        return f"Image for {self.rma}"


# 🔹 RMA FILE UPLOAD (PDF)
class RMAFile(models.Model):
    rma = models.ForeignKey(
        RMA, on_delete=models.CASCADE, related_name="files"
    )
    file = models.FileField(upload_to="rma/files/")

    def __str__(self):
        return f"File for {self.rma}"


# ------------------------------
# TRADE-IN MODEL
# ------------------------------
class TradeIn(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
    ]

    COMPANY_CHOICES = [
        ('2GO Group Inc','2GO Group Inc'),
        ('A.C Garcia Palm Oil Mill Corp.','A.C Garcia Palm Oil Mill Corp.'),
        ('ADELLE GRACE','ADELLE GRACE'),
        ('AGRI-BIO Philippines', 'AGRI-BIO Philippines'),
        ('AIM Global','AIM Global'),
        ('Alliance in Motion Global','Alliance in Motion Global'),
        ('AMWSLAI', 'AMWSLAI'),
        ('ARB Demo Unit','ARB Demo Unit'),
        ('ARB Logography', 'ARB Logography'),
        ('ARB Technical Asset', 'ARB Technical Asset'),
        ('Bacoor','Bacoor'),
        ('Benzar','Benzar'),
        ('Brgy. Norte Ugong', 'Brgy. Norte Ugong'),
        ('CABARRUS','CABARRUS'),
        ('Career Express','Career Express'),
        ('Cavite State University','Cavite State University'),
        ('COAST GUARD','COAST GUARD'),
        ('CRISTORA','CRISTORA'),
        ('DAR AL ULOOM','DAR AL ULOOM'),
        ('DIGIFLASH','DIGIFLASH'),
        ('Diversify (HGS)','Diversify (HGS)'),
        ('Doris General Merch.','Doris General Merch.'),
        ('Dynacrest','Dynacrest'),
        ('Easytrip', 'Easytrip'),
        ('ELID','ELID'),
        ('EMS','EMS'),
        ('Enshored-Cebu','Enshored-Cebu'),
        ('Enshored-Manila','Enshored-Manila'),
        ('EPSON','EPSON'),
        ('ETIQA','ETIQA'),
        ('GEMS Training','GEMS Training'),
        ('Gil Lirios','Gil Lirios'),
        ('Global Mode Manpower Services','Global Mode Manpower Services'),
        ('Guang Ming','Guang Ming'),
        ('Holland Park Condominium Corp.','Holland Park Condominium Corp.'),
        ('IDSMED','IDSMED'),
        ('ISU-CABAGAN','ISU-CABAGAN'),
        ('ISS Facility Services Phils Inc.','ISS Facility Services Phils Inc.'),
        ('ITBS','ITBS'),
        ('JVC Security','JVC Security'),
        ('Kito-Kiko','Kito-Kiko'),
        ('Lead Educational','Lead Educational'),
        ('LGU Cainta', 'LGU Cainta'),
        ('Lyceum Laguna','Lyceum Laguna'),
        ('Magni-Point Enterprise','Magni-Point Enterprise'),
        ('Maren Banaag','Maren Banaag'),
        ('Masbate Colleges','Masbate Colleges'),
        ('Mayor AL','Mayor AL'),
        ('MESCO','MESCO'),
        ('MESLA','MESLA'),
        ('Metro Shoppers','Metro Shoppers'),
        ('Municipal Of CABAGAN Isabela','Municipal Of CABAGAN Isabela'),
        ('Municipality of Tanza','Municipality of Tanza'),
        ('ORBIX','ORBIX'),
        ('PAFCPIC','PAFCPIC'),
        ('PANRAMA','PANRAMA'),
        ('PCII-PCC','PCII-PCC'),
        ('Private Corporation', 'Private Corporation'),
        ('Provincial Government of Isabela (Capitol)', 'Provincial Government of Isabela (Capitol)'),
        ('PTCII','PTCII'),
        ('SCMC', 'SCMC'),
        ('SELEGNA','SELEGNA'),
        ('SMDC','SMDC'),
        ('Squidpay','Squidpay'),
        ('Sta. Clara','Sta. Clara'),
        ('TGP Pharma','TGP Pharma'),
        ('TIVOLI','TIVOLI'),
        ('Torres Technology','Torres Technology'),
        ('USPF','USPF'),
        ('Victoy 77','Victory 77'),
        ('PUEBLO','PUEBLO'),
        ('LASAC','LASAC'),
        ('MFR','MFR'),
        ('ORVIXS','ORVIXS'),
        ('All Cards','All Cards'),
        ('DMCI','DMCI'),
        ('Servant','Servant'),
        ('Angles Beach Club Resort Corp.','Angles Beach Club Resort Corp.'),
        ('CJ Clemente','CJ Clemente'),
        ("Army's Angel","Army's Angel"),
        ('Connell Bros','Connell Bros'),
        ('CAAP','CAAP'),
        ('Flor Ragua/Francis Ragua','Flor Ragua/Francis Ragua'),
        ('Stellar Expedient Manpower DevT. Corp.','Stellar Expedient Manpower DevT. Corp.'),
        ('DIFF SIGMA','DIFF SIGMA'),
        ('Genesis','Genesis'),
        ('Mount Carmel','Mount Carmel'),
        ('Monlimar','Monlimar'),
        ('Getwell Health System','Getwell Health System'),
        ('Bayan ng Binangonan','Bayan ng Binangonan'),
        ('ICAM','ICAM'),
        ('ABC Hotel','ABC Hotel'),
        ('Slimmers World','Slimmers World'),
        ('St. Michael Institute','St. Michael Institute'),
        ('Watsons','Watsons'),
        ('Singapore School Manila','Singapore School Manila'),
        ('Singapore School Clark','Singapore School Clark'),
        ('Almer Corporation','Almer Corporation'),
        ('Mother Perpetua Parochial School','Mother Perpetua Parochial School'),
        ('Lipa City Colleges','Lipa City Colleges'),
        ('AVT Trading','AVT Trading'),
        ('Global EMS','Global EMS'),
        ('OOCL','OOCL'),
        ('Others','Others'),
    ]

    MODEL_CHOICES = [
        # Printers
        ('Pointman Nuvia N20', 'Pointman Nuvia N20'),
        ('Pointman Nuvia N30', 'Pointman Nuvia N30'),
        ('Zebra ZXP Series 3', 'Zebra ZXP Series 3'),
        ('Zebra ZXP Series 7', 'Zebra ZXP Series 7'),
        ('Zebra ZXP Series 8', 'Zebra ZXP Series 8'),
        ('Zebra ZXP Series 9', 'Zebra ZXP Series 9'),
        ('Zebra ZC300','Zebra ZC300'),
        ('Magicard Enduro Neo', 'Magicard Enduro Neo'),
        ('Magicard Rio Pro','Magicard Rio Pro'),
        ('Magicard Rio Pro 360', 'Magicard Rio Pro 360'),
        ('Magicard 300 Neo', 'Magicard 300 Neo'),
        ('Magicard 360 Neo', 'Magicard 360 Neo'),
        ('Magicard Ultima', 'Magicard Ultima'),
        ('DNP CX-D80', 'DNP CX-D80'),
    ]

    # Core fields
    model_name = models.CharField(max_length=255, choices=MODEL_CHOICES, verbose_name="Model Name")
    company = models.CharField(max_length=255, choices=COMPANY_CHOICES, default='ARB Logography', verbose_name="Company")
    serial_number = models.CharField(max_length=100, verbose_name="Serial Number", unique=True)
    head_no = models.CharField(max_length=100, blank=True, null=True, verbose_name="Head No.")
    accessories = models.TextField(blank=True, null=True, verbose_name="Accessories")
    issue_problem = models.TextField(verbose_name="Issue/Problem")
    unit_replace = models.TextField(blank=True, null=True, verbose_name="Unit Replace")
    remarks = models.TextField(blank=True, null=True, verbose_name="Remarks")
    trade_in_date = models.DateField(default=timezone.now, verbose_name="Trade-In Date")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending', verbose_name="Status")
    
    # Prepared by (auto-filled with logged-in user)
    prepared_by = models.CharField(max_length=255, blank=True, null=True, verbose_name="Prepared By")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.model_name} ({self.serial_number})"

    class Meta:
        verbose_name = "Trade-In"
        verbose_name_plural = "Trade-Ins"
        ordering = ['-trade_in_date']


# ------------------------------
# MULTIPLE IMAGE UPLOAD (jpg/png)
# ------------------------------
class TradeInImage(models.Model):
    trade_in = models.ForeignKey(
        TradeIn, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="trade_in/images/")

    def __str__(self):
        return f"Image for {self.trade_in}"


# ------------------------------
# PDF ATTACHMENT WITH PREVIEW
# ------------------------------
class TradeInFile(models.Model):
    trade_in = models.ForeignKey(
        TradeIn, on_delete=models.CASCADE, related_name="files"
    )
    file = models.FileField(upload_to="trade_in/files/")

    def __str__(self):
        return f"File for {self.trade_in}"
    

# ------------------------------
# STOCKS - MODEL
# ------------------------------    
    
class Stock(models.Model):
    """
    Inventory management for consumables and spare parts.
    Tracks stock levels, suppliers, pricing, and movement history.
    """
    
    # Stock Status Choices
    STATUS_CHOICES = [
        ('In Stock', 'In Stock'),
        ('Low Stock', 'Low Stock'),
        ('Out of Stock', 'Out of Stock'),
        ('On Order', 'On Order'),
        ('Discontinued', 'Discontinued'),
    ]
    
    # Category Choices (based on your business)
    CATEGORY_CHOICES = [
        ('Biometric', 'Biometric'),
        ('Camera', 'Camera'),
        ('Cards', 'Cards'),
        ('Cleaning kit', 'Cleaning kit'),
        ('Door Access Control', 'Door Access Control'),
        ('ID Holder', 'ID Holder'),
        ('Label','Laber'),
        ('Network','Network'),
        ('Pre-printed Cards', 'Pre-printed Cards'),
        ('Reader','Reader'),
        ('Ribbon','Ribbon'),
        ('Signature Tablet','Signature Tablet'),
        ('Turnstile','Turnstile'),
    ]
    
    # Supplier Choices (NEW!)
    SUPPLIER_CHOICES = [
        ('ALICE', 'ALICE'),
        ('CSS', 'CSS'),
        ('CKI', 'CKI'),
        ('CLEMENTE', 'CLEMENTE'),
        ('DONGGUAN', 'DONGGUAN'),
        ('KEN ALCANTARA', 'KEN ALCANTARA'),
        ('NEWTON', 'NEWTON'),
        ('TURBOO', 'TURBOO'),
        ('YISTAR', 'YISTAR'),
        ('ZF CARD/KELLY', 'ZF CARD/KELLY'),
        ('ZKS TRADING', 'ZKS TRADING'),
    ]
    
    # Item Name Choices (NEW!)
    ITEM_NAME_CHOICES = [
        # Cards
        ('EASYTRIP CARDS (BLUE)', 'EASYTRIP CARDS (BLUE)'),
        ('MIFARE Classic 1KB (13.56MHz)', 'MIFARE Classic 1KB (13.56MHz)'),
        ('MIFARE Classic 1KB (13.56MHz) - landscape', 'MIFARE Classic 1KB (13.56MHz) - landscape'),
        ('MIFARE Classic 1KB (13.56MHz) - portrait', 'MIFARE Classic 1KB (13.56MHz) - portrait'),
        ('MIFARE DESFIRE EV1 4K CARD BLANK', 'MIFARE DESFIRE EV1 4K CARD BLANK'),
        ('MIFARE DESFIRE EV1 4K CARD W/ BLACK MAGSTRIPE HICO', 'MIFARE DESFIRE EV1 4K CARD W/ BLACK MAGSTRIPE HICO'),
        ('MIFARE DESFIRE EV1 4K CARD W/ MAGSTRIPE HICO GOLD', 'MIFARE DESFIRE EV1 4K CARD W/ MAGSTRIPE HICO GOLD'),
        ('MIFARE Ultralight-C', 'MIFARE Ultralight-C'),
        ('PROXIMITY 125KHZ', 'PROXIMITY 125KHZ'),
        ('PROXIMITY 125KHZ - BLUISH', 'PROXIMITY 125KHZ - BLUISH'),
        ('Proximity w/o serial number (125KHz)', 'Proximity w/o serial number (125KHz)'),
        ('PVC (bluish)', 'PVC (bluish)'),
        ('PVC (yellowish)', 'PVC (yellowish)'),
        ('PVC 0.76mm', 'PVC 0.76mm'),
        ('PVC with signature panel (landscape)', 'PVC with signature panel (landscape)'),
        ('PVC with signature panel (portrait)', 'PVC with signature panel (portrait)'),
        
        # Cleaning Supplies
        ('MAGICARD (300NEO/ 360NEO/ Rio Pro)', 'MAGICARD (300NEO/ 360NEO/ Rio Pro)'),
        ('MAGICARD (300NEO/ 360NEO/ Rio Pro) (C)', 'MAGICARD (300NEO/ 360NEO/ Rio Pro) (C)'),
        ('MAGICARD ULTIMA (C)', 'MAGICARD ULTIMA (C)'),
        ('MAGICARD ULTIMA_card', 'MAGICARD ULTIMA_card'),
        ('MAGICARD ULTIMA_E9887', 'MAGICARD ULTIMA_E9887'),
        ('MAGICARD ULTIMA_swab', 'MAGICARD ULTIMA_swab'),
        ('MAGICARD ULTIMA_wipe', 'MAGICARD ULTIMA_wipe'),
        ('Zebra Y Roller (double-sided) - cleaning card', 'Zebra Y Roller (double-sided) - cleaning card'),
        ('Zebra ZXP Series 3 - feeder cleaning card', 'Zebra ZXP Series 3 - feeder cleaning card'),
        ('Zebra ZXP Series 3 - printer cleaning card', 'Zebra ZXP Series 3 - printer cleaning card'),
        ('Zebra ZXP Series 3 (105999-302)', 'Zebra ZXP Series 3 (105999-302)'),
        ('Zebra ZXP Series 3 (105999-302) (C)', 'Zebra ZXP Series 3 (105999-302) (C)'),
        ('Zebra ZXP Series 7 Print Station Cleaning Kit - feeder cleaning card (C)', 'Zebra ZXP Series 7 Print Station Cleaning Kit - feeder cleaning card (C)'),
        ('Zebra ZXP Series 7 Print Station Cleaning Kit - printer cleaning card (C)', 'Zebra ZXP Series 7 Print Station Cleaning Kit - printer cleaning card (C)'),
        
        # Card Cases
        ('Hard case (landscape)', 'Hard case (landscape)'),
        ('Hard case (landscape) - NEW', 'Hard case (landscape) - NEW'),
        ('Hard case (portrait)', 'Hard case (portrait)'),
        ('Hard case (portrait) - NEW', 'Hard case (portrait) - NEW'),
        
        # Business Cards
        ('MPT Mobility business card (DIBZ)', 'MPT Mobility business card (DIBZ)'),
        ('MPT Mobility business card (Drive & Dine/ D&D)', 'MPT Mobility business card (Drive & Dine/ D&D)'),
        ('MPT Mobility business card (MPT)', 'MPT Mobility business card (MPT)'),
        ('MPT Mobility business card (MPTC) PERSONALIZED BACK', 'MPT Mobility business card (MPTC) PERSONALIZED BACK'),
        ('MPT Mobility business card (On Hub)', 'MPT Mobility business card (On Hub)'),
        ('MPT Mobility business card (Spot On)', 'MPT Mobility business card (Spot On)'),
        ('MPT Mobility business card (Spot On) with EASYTRIP', 'MPT Mobility business card (Spot On) with EASYTRIP'),
        ('PETRO GAZZ Offset Preprinted Mifare card 1kb (SMART CARD)', 'PETRO GAZZ Offset Preprinted Mifare card 1kb (SMART CARD)'),
        ('Aeneas Cuisine (Proximity)', 'Aeneas Cuisine (Proximity)'),
        
        # Ribbons - Magicard
        ('MAGICARD MA1000 - WHITE Monochrome', 'MAGICARD MA1000 - WHITE Monochrome'),
        ('MAGICARD MA1000K - Black Monochrome', 'MAGICARD MA1000K - Black Monochrome'),
        ('Dascom Transfer Film', 'Dascom Transfer Film'),
        ('MAGICARD MA1000 - WHITE Monochrome (C)', 'MAGICARD MA1000 - WHITE Monochrome (C)'),
        ('MAGICARD MA1000K - Black Monochrome (C)', 'MAGICARD MA1000K - Black Monochrome (C)'),
        ('MAGICARD MA1000K - Silver Monochrome', 'MAGICARD MA1000K - Silver Monochrome'),
        ('MAGICARD MA300 YMCKO_RIO PRO', 'MAGICARD MA300 YMCKO_RIO PRO'),
        ('MAGICARD MC300YMCKO_300 NEO', 'MAGICARD MC300YMCKO_300 NEO'),
        ('MAGICARD MN300YMCKO_360 NEO', 'MAGICARD MN300YMCKO_360 NEO'),
        ('Magicard MP 100 YMCKO/4', 'Magicard MP 100 YMCKO/4'),
        ('MAGICARD Ultima - HE1000RT retransfer film', 'MAGICARD Ultima - HE1000RT retransfer film'),
        ('MAGICARD Ultima - HE1000YMCK dye film', 'MAGICARD Ultima - HE1000YMCK dye film'),
        ('MAGICARD Ultima - HE750 YMCKS dye film', 'MAGICARD Ultima - HE750 YMCKS dye film'),
        
        # Ribbons - Zebra
        ('Zebra iSeries Mono-Clear Transfer Film', 'Zebra iSeries Mono-Clear Transfer Film'),
        ('Zebra YMCK Color Ribbon', 'Zebra YMCK Color Ribbon'),
        ('Zebra ZC100/ZC300 - YMCKO', 'Zebra ZC100/ZC300 - YMCKO'),
        ('Zebra ZXP Series 3 - Black Monochrome', 'Zebra ZXP Series 3 - Black Monochrome'),
        ('Zebra ZXP Series 3 - Black Monochrome (C)', 'Zebra ZXP Series 3 - Black Monochrome (C)'),
        ('Zebra ZXP Series 3 - YMCKO', 'Zebra ZXP Series 3 - YMCKO'),
        ('Zebra ZXP Series 3 - YMCKO (C)', 'Zebra ZXP Series 3 - YMCKO (C)'),
        ('Zebra ZXP Series 7 - Black Monochrome', 'Zebra ZXP Series 7 - Black Monochrome'),
        ('Zebra ZXP Series 7 - YMCKO', 'Zebra ZXP Series 7 - YMCKO'),
        ('Zebra ZXP Series 7 - YMCKO (C)', 'Zebra ZXP Series 7 - YMCKO (C)'),
        
        # Biometric Devices
        ('AI01 WDR AI Face Recognition', 'AI01 WDR AI Face Recognition'),
        ('AI07F WDR AI Face Recognition', 'AI07F WDR AI Face Recognition'),
        ('AI07FC/WD07FC AI Face Recognition', 'AI07FC/WD07FC AI Face Recognition'),
        ('AI21 WDR AI Face Recognition', 'AI21 WDR AI Face Recognition'),
        
        # Access Control Parts
        ('12 VOLTS DC BUZZER', '12 VOLTS DC BUZZER'),
        ('12VDC 5A POWER SUPPLY', '12VDC 5A POWER SUPPLY'),
        ('433 MHZ RF WIRELESS REMOTE CONTROL SWITCH', '433 MHZ RF WIRELESS REMOTE CONTROL SWITCH'),
        ('Buzzer', 'Buzzer'),
        ('E09-A No Touch Exit Button', 'E09-A No Touch Exit Button'),
        ('E20-A Break Glass Fire Emergency Exit Release', 'E20-A Break Glass Fire Emergency Exit Release'),
        ('EM LOCK (Magnetic Lock)', 'EM LOCK (Magnetic Lock)'),
        ('Emergency Break Glass (EBG)', 'Emergency Break Glass (EBG)'),
        ('FIRE ALARM', 'FIRE ALARM'),
        ('L BRACKET', 'L BRACKET'),
        ('M280C 280kg Magnetic Lock', 'M280C 280kg Magnetic Lock'),
        ('P07-L 12V5A Power Supply Box With LED', 'P07-L 12V5A Power Supply Box With LED'),
        ('PANASONIC SEALED RECHARGABLE BATTERY', 'PANASONIC SEALED RECHARGABLE BATTERY'),
        ('Remote Control 12volts', 'Remote Control 12volts'),
        ('Remote Control 5volts', 'Remote Control 5volts'),
        ('TLEB101 (NO TOUCH EXIT BUTTON)', 'TLEB101 (NO TOUCH EXIT BUTTON)'),
        ('XM-H20 3D Face&Fingerprint Smart Lock with Tuya APP', 'XM-H20 3D Face&Fingerprint Smart Lock with Tuya APP'),
        ('XM-H20 3D Fingerprint Smart Lock with Tuya APP', 'XM-H20 3D Fingerprint Smart Lock with Tuya APP'),
        ('Z BRACKET', 'Z BRACKET'),
        ('ZKTECO (EXIT BUTTON) TLEB101', 'ZKTECO (EXIT BUTTON) TLEB101'),
        ('ZKTECO DOOR RELEASE', 'ZKTECO DOOR RELEASE'),
        ('ZLB280 280KG Magnetic Lock ZL Bracket', 'ZLB280 280KG Magnetic Lock ZL Bracket'),
        
        # Other Parts
        ('Access Controller', 'Access Controller'),
        ('EF3213 single core', 'EF3213 single core'),
        ('InPlay WebCam HD 1080P', 'InPlay WebCam HD 1080P'),
        ('WebCam Full HD 1080P', 'WebCam Full HD 1080P'),
        ('GHL (for POS) thermal paper', 'GHL (for POS) thermal paper'),
        
        # RFID
        ('RFID book label - SKU : ZK-RFID9907', 'RFID book label - SKU : ZK-RFID9907'),
        ('RFID Pet-type (Silver)', 'RFID Pet-type (Silver)'),
        ('RFID Sticker', 'RFID Sticker'),
        ('RFID Sticker 4418 - small', 'RFID Sticker 4418 - small'),
        ('Ceiling Mounted Antenna RFID Reader', 'Ceiling Mounted Antenna RFID Reader'),
        ('Ceiling Mounted RFID Integrated Reader', 'Ceiling Mounted RFID Integrated Reader'),
        ('Desktop Passive UHF RFID', 'Desktop Passive UHF RFID'),
        ('NFC', 'NFC'),
        ('Nordson PRO RF1 (all metal card reader)', 'Nordson PRO RF1 (all metal card reader)'),
        ('PROMAG (PCR330M)', 'PROMAG (PCR330M)'),
        ('QR Code', 'QR Code'),
        ('Reader/Writer', 'Reader/Writer'),
        ('UHF Fixed RFID Reader - 4 port', 'UHF Fixed RFID Reader - 4 port'),
        ('USB RFID (full item name?)', 'USB RFID (full item name?)'),
        
        # Signature Pads
        ('TOPAZ T-LBK460-HSB-R', 'TOPAZ T-LBK460-HSB-R'),
        ('TOPAZ TS460', 'TOPAZ TS460'),
    ]
    
    # Basic Information
    item_name = models.CharField(
        max_length=255,
        choices=ITEM_NAME_CHOICES,  # NOW A DROPDOWN!
        verbose_name="Item Name",
        help_text="Select item from dropdown"
    )
    
    sku = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="SKU/Serial Number",
        help_text="Stock Keeping Unit or part serial number"
    )
    
    category = models.CharField(
        max_length=100,
        choices=CATEGORY_CHOICES,
        verbose_name="Category"
    )
    
    supplier = models.CharField(
        max_length=255,
        choices=SUPPLIER_CHOICES,  # NOW A DROPDOWN!
        verbose_name="Supplier",
        help_text="Select supplier from dropdown"
    )
    
    # Pricing
    acquisition_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Acquisition Price",
        help_text="Purchase price per unit"
    )
    
    # Stock Information
    current_stock = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Current Stock",
        help_text="Current quantity in stock"
    )
    
    minimum_stock = models.IntegerField(
        default=5,
        validators=[MinValueValidator(0)],
        verbose_name="Minimum Stock Level",
        help_text="Alert when stock falls below this level"
    )
    
    stock_status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default='In Stock',
        verbose_name="Stock Status"
    )
    
    # Last Stock In (Receiving)
    last_in_qty = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Last In (Qty)",
        help_text="Quantity received in last order"
    )
    
    last_in_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Last In (Order Date)",
        help_text="Date of last stock receipt"
    )
    
    # Last Stock Out (Release/Usage)
    last_out_qty = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Last Out (Qty)",
        help_text="Quantity released/used in last transaction"
    )
    
    last_out_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Last Out (Date Released)",
        help_text="Date of last stock release"
    )
    
    # Additional Information
    remarks = models.TextField(
        blank=True,
        verbose_name="Remarks/Notes",
        help_text="Additional notes about this stock item"
    )
    
    location = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Storage Location",
        help_text="Warehouse location, shelf, bin, etc."
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Stock Item"
        verbose_name_plural = "Stocks"
        ordering = ['item_name']
        
    def __str__(self):
        return f"{self.item_name} ({self.sku}) - {self.current_stock} units"
    
    def save(self, *args, **kwargs):
        """Auto-update stock status based on current stock level"""
        if self.current_stock == 0:
            self.stock_status = 'Out of Stock'
        elif self.current_stock <= self.minimum_stock:
            self.stock_status = 'Low Stock'
        elif self.stock_status not in ['On Order', 'Discontinued']:
            self.stock_status = 'In Stock'
        
        super().save(*args, **kwargs)
    
    def is_low_stock(self):
        """Check if stock is below minimum level"""
        return self.current_stock <= self.minimum_stock
    
    def total_value(self):
        """Calculate total value of current stock"""
        if self.acquisition_price is None:
            return 0
        return self.current_stock * self.acquisition_price


class StockMovement(models.Model):
    """
    Track all stock movements (in/out) for audit trail.
    This creates a complete history of stock transactions.
    """
    
    MOVEMENT_TYPE_CHOICES = [
        ('IN', 'Stock In (Receipt)'),
        ('OUT', 'Stock Out (Release)'),
        ('ADJUST', 'Adjustment'),
        ('RETURN', 'Return'),
    ]
    
    stock_item = models.ForeignKey(
        Stock,
        on_delete=models.CASCADE,
        related_name='movements',
        verbose_name="Stock Item"
    )
    
    movement_type = models.CharField(
        max_length=10,
        choices=MOVEMENT_TYPE_CHOICES,
        verbose_name="Movement Type"
    )
    
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Quantity"
    )
    
    date = models.DateField(
        verbose_name="Movement Date"
    )
    
    reference = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Reference Number",
        help_text="PO number, Job ticket, Invoice, etc."
    )
    
    remarks = models.TextField(
        blank=True,
        verbose_name="Remarks"
    )
    
    performed_by = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Performed By",
        help_text="Person who performed this transaction"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Stock Movement"
        verbose_name_plural = "Stock Movements"
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.movement_type} - {self.stock_item.item_name} - {self.quantity} units ({self.date})"
    
    def save(self, *args, **kwargs):
        """Update stock levels when movement is saved"""
        is_new = self.pk is None
        
        if is_new:
            # Update stock item
            stock = self.stock_item
            
            if self.movement_type == 'IN':
                # Add to stock
                stock.current_stock += self.quantity
                stock.last_in_qty = self.quantity
                stock.last_in_date = self.date
            elif self.movement_type == 'OUT':
                # Remove from stock
                stock.current_stock -= self.quantity
                if stock.current_stock < 0:
                    stock.current_stock = 0
                stock.last_out_qty = self.quantity
                stock.last_out_date = self.date
            elif self.movement_type == 'ADJUST':
                # Adjustment (can be + or -)
                # Use negative quantity for reduction
                stock.current_stock += self.quantity
                if stock.current_stock < 0:
                    stock.current_stock = 0
            
            stock.save()
        
        super().save(*args, **kwargs)