from rest_framework import serializers
from PCShop.models import Component, Category, Manufacturer, Order, OrderItem, PcBuild, PcBuildImage, Profile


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
    total_price = serializers.SerializerMethodField()

    def get_total_price(self, instance):
        return sum(
            (item.price or 0) * (item.quantity or 0)
            for item in instance.orderitem_set.all()
        )

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['customer'] = user
        if not (user.is_superuser or user.profile.role == Profile.Role.manager):
            validated_data['status'] = Order.Status.new
        return super().create(validated_data)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_username', 'customer_name', 'customer_phone', 'status', 'date', 'time', 'total_price']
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
    def validate(self, attrs):
        order = attrs.get('order')
        product = attrs.get('product')
        quantity = attrs.get('quantity')
        user = self.context['request'].user

        if not order or not product or not quantity or quantity <= 0:
            raise serializers.ValidationError('Укажите заказ, товар и количество больше 0')

        if not (user.is_superuser or user.profile.role == Profile.Role.manager):
            if order.customer != user:
                raise serializers.ValidationError('Нельзя добавлять товары в чужой заказ')

        if product.stock is not None:
            available = product.stock
            if self.instance and self.instance.product == product:
                available += self.instance.quantity or 0
            if quantity > available:
                raise serializers.ValidationError(f'На складе осталось только {available} шт.')

        if order.status != Order.Status.new:
            raise serializers.ValidationError('Менять состав можно только у заказа со статусом «Новый»')

        return attrs

    def create(self, validated_data):
        product = validated_data['product']
        validated_data['price'] = product.price
        if product.stock is not None:
            product.stock -= validated_data['quantity']
            product.save()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if instance.product and instance.product.stock is not None:
            instance.product.stock += instance.quantity or 0
            instance.product.save()

        product = validated_data['product']
        product.refresh_from_db()
        validated_data['price'] = product.price
        if product.stock is not None:
            product.stock -= validated_data['quantity']
            product.save()
        return super().update(instance, validated_data)

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'quantity', 'price']
        read_only_fields = ['price']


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