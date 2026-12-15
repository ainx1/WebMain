from rest_framework import serializers
from PCShop.models import Component, Category, Manufacturer, Order, OrderItem, PcBuild, PcBuildImage


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'image']


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name', 'country']


class ComponentSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    manufacturer = ManufacturerSerializer(read_only=True)

    class Meta:
        model = Component
        fields = ['id', 'name', 'category', 'manufacturer', 'price', 'stock', 'description', 'image']


class OrderSerializer(serializers.ModelSerializer):
    customer_username = serializers.CharField(source='customer.username', read_only=True)

    def create(self, validated_data):
        if 'request' in self.context and self.context['request'].user.is_authenticated:
            validated_data['customer'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_username', 'customer_name', 'customer_phone', 'status', 'date', 'time']
        read_only_fields = ['customer']


class OrderItemSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)
    product = ComponentSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'quantity', 'price']

class ComponentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Component
        fields = ['id', 'name', 'category', 'manufacturer', 'price', 'stock', 'description', 'image']


class OrderItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'quantity', 'price']


class PcBuildCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PcBuild
        fields = ['id', 'name', 'product', 'image']

class PcBuildImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PcBuildImage
        fields = ['id', 'pc_build', 'image']

class PcBuildSerializer(serializers.ModelSerializer):
    product = ComponentSerializer(many=True, read_only=True)
    images = PcBuildImageSerializer(many=True, read_only=True)

    class Meta:
        model = PcBuild
        fields = ['id', 'name', 'product', 'image', 'images']