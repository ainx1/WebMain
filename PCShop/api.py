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
    Component,
    Category, 
    Manufacturer, 
    Order, OrderItem,
    PcBuild,
    PcBuildImage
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
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Category.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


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
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Manufacturer.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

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
        stats = Component.objects.aggregate(
            count=Count("*"),
            avg_price=Avg("price"),
            max_price=Max("price"),
            min_price=Min("price"),
            avg_stock=Avg("stock"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Order.objects.select_related('customer')
    serializer_class = OrderSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            customer_id = self.request.query_params.get('customer')
            if customer_id:
                qs = qs.filter(customer_id=customer_id)
            return qs

        return qs.filter(customer=self.request.user)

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
    queryset = OrderItem.objects.select_related('order', 'order__customer', 'product', 'product__category', 'product__manufacturer')
    serializer_class = OrderItemSerializer

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return OrderItemCreateSerializer
        return super().get_serializer_class()
    class StatsSerializer(serializers.Serializer):
            count = serializers.IntegerField()
            avg_quantity = serializers.FloatField(allow_null=True)
            max_quantity = serializers.IntegerField(allow_null=True)
            avg_price = serializers.FloatField(allow_null=True)
            max_price = serializers.IntegerField(allow_null=True)
            min_price = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = OrderItem.objects.aggregate(
            count=Count("*"),
            avg_quantity=Avg("quantity"),
            max_quantity=Max("quantity"),
            avg_price=Avg("price"),
            max_price=Max("price"),
            min_price=Min("price"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class PcBuildViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PcBuild.objects.prefetch_related('product__category', 'product__manufacturer', 'images')
    serializer_class = PcBuildSerializer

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
        stats = PcBuild.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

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

class PcBuildImageViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PcBuildImage.objects.all()
    serializer_class = PcBuildImageSerializer