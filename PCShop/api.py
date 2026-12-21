import time
import pyotp
from rest_framework.permissions import IsAuthenticated
from PCShop.permissions import TotpRequired, OrderTotpPermission

import io
from django.http import FileResponse
from openpyxl import Workbook

from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, serializers
from rest_framework.decorators import action
from rest_framework.response import Response


from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from django.db.models import Avg, Count, Max, Min



from PCShop.models import (
    Profile,
    Component,
    Category, 
    Manufacturer, 
    Order, OrderItem,
    PcBuild,
    PcBuildImage,
)

from PCShop.serializers import (
    ComponentSerializer,
    CategorySerializer,
    ManufacturerSerializer,
    OrderSerializer,
    OrderItemSerializer,
    PcBuildImageSerializer,
    PcBuildSerializer,
    ComponentCreateSerializer,
    OrderItemCreateSerializer,
    PcBuildCreateSerializer
)


class CategoryViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [TotpRequired]
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    
    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)
        return qs


class ManufacturerViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer
    permission_classes = [TotpRequired]
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        country = self.request.query_params.get('country')
        if name:
            qs = qs.filter(name__icontains=name)
        if country:
            qs = qs.filter(country__icontains=country)
        return qs

class ComponentViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Component.objects.select_related('category', 'manufacturer')
    serializer_class = ComponentSerializer
    permission_classes = [TotpRequired]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ComponentCreateSerializer
        return super().get_serializer_class()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_price = serializers.FloatField(allow_null=True)
        max_price = serializers.IntegerField(allow_null=True)
        min_price = serializers.IntegerField(allow_null=True)
        avg_stock = serializers.FloatField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg_price=Avg("price"),
            max_price=Max("price"),
            min_price=Min("price"),
            avg_stock=Avg("stock"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(methods=['GET'], detail=False, url_path='generate-excel')
    def generate_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        ws.title = "Комплектующие"

        ws.append(['ID', 'Наименование', 'Категория', 'Производитель', 'Цена', 'Остаток', 'Описание'])

        for c in self.get_queryset():
            ws.append([
                c.id,
                c.name,
                c.category.name if c.category else '',
                c.manufacturer.name if c.manufacturer else '',
                c.price,
                c.stock,
                c.description or '',
            ])

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        return FileResponse(
            buffer,
            as_attachment=True,
            filename="ComponentsPC.xlsx",
        )
    
    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        description = self.request.query_params.get('description')
        category = self.request.query_params.get('category')
        manufacturer = self.request.query_params.get('manufacturer')
        price_min = self.request.query_params.get('price_min')
        price_max = self.request.query_params.get('price_max')
        stock_min = self.request.query_params.get('stock_min')
        stock_max = self.request.query_params.get('stock_max')

        if name:
            qs = qs.filter(name__icontains=name)
        if description:
            qs = qs.filter(description__icontains=description)
        if category:
            qs = qs.filter(category_id=category)
        if manufacturer:
            qs = qs.filter(manufacturer_id=manufacturer)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)
        if stock_min:
            qs = qs.filter(stock__gte=stock_min)
        if stock_max:
            qs = qs.filter(stock__lte=stock_max)
        return qs

class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Order.objects.select_related('customer').prefetch_related('orderitem_set').order_by('-id')
    serializer_class = OrderSerializer
    permission_classes = [OrderTotpPermission]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser or self.request.user.profile.role == Profile.Role.manager:
            customer_id = self.request.query_params.get('customer')
            if customer_id:
                qs = qs.filter(customer_id=customer_id)
        else:
            qs = qs.filter(customer=self.request.user)
        
        order_id = self.request.query_params.get('id')
        customer_name = self.request.query_params.get('customer_name')
        customer_phone = self.request.query_params.get('customer_phone')
        status = self.request.query_params.get('status')
        date = self.request.query_params.get('date')
        time = self.request.query_params.get('time')
        

        if order_id:
            qs = qs.filter(id=order_id)
        if customer_name:
            qs = qs.filter(customer_name__icontains=customer_name)
        if customer_phone:
            qs = qs.filter(customer_phone__icontains=customer_phone)
        if status:
            qs = qs.filter(status__icontains=status)
        if date:
            qs = qs.filter(date=date)
        if time:
            qs = qs.filter(time__gte=time)

        return qs
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    
class OrderItemViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = OrderItem.objects.select_related(
        'order', 'order__customer', 'product', 'product__category', 'product__manufacturer'
    ).prefetch_related('order__orderitem_set').order_by('-id')
    serializer_class = OrderItemSerializer
    permission_classes = [OrderTotpPermission]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return OrderItemCreateSerializer
        return super().get_serializer_class()
    
    def perform_destroy(self, instance):
        if instance.product and instance.product.stock is not None and instance.quantity:
            instance.product.stock += instance.quantity
            instance.product.save()
        super().perform_destroy(instance)
    class StatsSerializer(serializers.Serializer):
            count = serializers.IntegerField()
            avg_quantity = serializers.FloatField(allow_null=True)
            max_quantity = serializers.IntegerField(allow_null=True)
            avg_price = serializers.FloatField(allow_null=True)
            max_price = serializers.IntegerField(allow_null=True)
            min_price = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg_quantity=Avg("quantity"),
            max_quantity=Max("quantity"),
            avg_price=Avg("price"),
            max_price=Max("price"),
            min_price=Min("price"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    
    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not (self.request.user.is_superuser or self.request.user.profile.role == Profile.Role.manager):
            qs = qs.filter(order__customer=self.request.user)

        order = self.request.query_params.get('order')
        product = self.request.query_params.get('product')
        quantity_min = self.request.query_params.get('quantity_min')
        quantity_max = self.request.query_params.get('quantity_max')
        price_min = self.request.query_params.get('price_min')
        price_max = self.request.query_params.get('price_max')

        if order:
            qs = qs.filter(order_id=order)
        if product:
            qs = qs.filter(product_id=product)
        if quantity_min:
            qs = qs.filter(quantity__gte=quantity_min)
        if quantity_max:
            qs = qs.filter(quantity__lte=quantity_max)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)
        return qs
    
class PcBuildViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PcBuild.objects.prefetch_related('product__category', 'product__manufacturer', 'images').order_by('-id')
    serializer_class = PcBuildSerializer
    permission_classes = [TotpRequired]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return PcBuildCreateSerializer
        return super().get_serializer_class()
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    
    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        product = self.request.query_params.get('product')

        if name:
            qs = qs.filter(name__icontains=name)
        if product:
            qs = qs.filter(product=product)
        return qs

class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path='me', methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated,
        }
        if self.request.user.is_authenticated:
            data.update({
                'username': self.request.user.username,
                'id': self.request.user.id,
                'is_superuser': self.request.user.is_superuser,
                'role': self.request.user.profile.role,
                'phone': self.request.user.profile.phone,
                'address': self.request.user.profile.address,
                'totp_activated': bool(
                    request.session.get('totp_activated', False)
                    and time.time() <= request.session.get('totp_timeout', 0)
                ),
            })
        return Response(data=data)

    @action(detail=False, url_path='users', methods=['GET'])
    def get_users(self, request, *args, **kwargs):
        if not self.request.user.is_superuser:
            return Response([])
        users = User.objects.all().values('id', 'username')
        return Response(list(users))

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()
    
    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)
    
    @action(detail=False, url_path='refresh-totp', methods=['POST'], permission_classes=[IsAuthenticated])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(random_str)
        url = k.provisioning_uri(name=self.request.user.username, issuer_name="PCShop")
        return Response({"url": url})

    @action(detail=False, url_path='validate-totp', methods=['POST'], permission_classes=[IsAuthenticated])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        totp_key = self.request.user.profile.totp_key
        if not totp_key:
            return Response({'status': 'restricted'})

        k = pyotp.totp.TOTP(totp_key)
        if k.verify(serializer.validated_data['key']):
            request.session['totp_activated'] = True
            request.session['totp_timeout'] = time.time() + 3600  # время жизни 20 минут
            return Response({'status': 'ok'})

        request.session['totp_activated'] = False
        request.session['totp_timeout'] = 0
        return Response({'status': 'restricted'})
    
class PcBuildImageViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PcBuildImage.objects.all()
    serializer_class = PcBuildImageSerializer
    permission_classes = [TotpRequired]