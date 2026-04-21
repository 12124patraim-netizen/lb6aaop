from abc import ABC, abstractmethod
from typing import List, Tuple

# 1. КОНТЕКСТ (Зовнішній стан)
class Context:
    """
    Тут я зберігаю координати та колір. Це зовнішній стан (Extrinsic), 
    який передається ззовні в метод малювання, щоб самі примітиви 
    залишалися легковаговими і не забивали пам'ять зайвими даними.
    """
    def __init__(self, x: float, y: float, color: str = "чорний"):
        self.x = x
        self.y = y
        self.color = color


# 2. БАЗОВИЙ ПРИСТОСУВАНЕЦЬ (Flyweight)

class Primitive(ABC):
    """Спільний інтерфейс для всіх моїх графічних примітивів."""
    @abstractmethod
    def draw(self, context: Context):
        pass

# 3. КОНКРЕТНІ ПРИСТОСУВАНЦІ

class Point(Primitive):
    """
    Точка. Згідно з умовою, вона не має внутрішнього стану взагалі. 
    Все беремо з переданого контексту.
    """
    def draw(self, context: Context):
        print(f" Малюю Точку у ({context.x}, {context.y}), колір: {context.color}")


class Circle(Primitive):
    """Окружність. Внутрішній стан - тільки радіус (Intrinsic state)."""
    def __init__(self, radius: float):
        self._radius = radius  

    def draw(self, context: Context):
        print(f" Малюю Окружність [Радіус: {self._radius}] у ({context.x}, {context.y}), колір: {context.color}")


class Square(Primitive):
    """Квадрат. Тут у внутрішньому стані зберігаю ширину і висоту."""
    def __init__(self, width: float, height: float):
        self._width = width    
        self._height = height  

    def draw(self, context: Context):
        print(f" Малюю Квадрат [Ш: {self._width}, В: {self._height}] у ({context.x}, {context.y}), колір: {context.color}")

# 4. ФАБРИКА (Flyweight Factory)

class PrimitiveFactory:
    """
    Моя фабрика пристосуванців. Кешує об'єкти в словнику _pool, щоб не плодити 
    нові екземпляри примітивів з однаковими параметрами.
    """
    _pool = {}

    @classmethod
    def get_point(cls) -> Point:
        if "point" not in cls._pool:
            cls._pool["point"] = Point()
            print(" [+] Створено новий об'єкт Точки у пам'яті.")
        return cls._pool["point"]

    @classmethod
    def get_circle(cls, radius: float) -> Circle:
        key = f"circle_{radius}"
        if key not in cls._pool:
            cls._pool[key] = Circle(radius)
            print(f" [+] Створено новий об'єкт Окружності (R={radius}) у пам'яті.")
        return cls._pool[key]

    @classmethod
    def get_square(cls, width: float, height: float) -> Square:
        key = f"square_{width}_{height}"
        if key not in cls._pool:
            cls._pool[key] = Square(width, height)
            print(f" [+] Створено новий об'єкт Квадрата (Ш={width}, В={height}) у пам'яті.")
        return cls._pool[key]

    @classmethod
    def get_pool_size(cls) -> int:
        return len(cls._pool)

# 5. КОМПОНУВАЛЬНИК (Composite / Нероздільний пристосуванець)

class Picture(Primitive):
    """
    Зображення. Як вимагається в завданні, це приклад патерну Компонувальник. 
    Я не кешую його у фабриці. Воно складається з колекції інших примітивів 
    і зберігає їхні відносні координати.
    """
    def __init__(self, name: str):
        self.name = name
        # Зберігаю кортежі: (Сам Примітив, Його відносне зміщення/колір)
        self._children: List[Tuple[Primitive, Context]] = []

    def add(self, primitive: Primitive, relative_context: Context):
        self._children.append((primitive, relative_context))

    def draw(self, base_context: Context):
        print(f"\n=== Починаю малювати '{self.name}' на базових координатах ({base_context.x}, {base_context.y}) ===")
        for child, rel_ctx in self._children:
            # Рахую абсолютні координати відносно базової точки мого малюнка
            abs_x = base_context.x + rel_ctx.x
            abs_y = base_context.y + rel_ctx.y
            
            # Якщо у примітива немає свого кольору, беру базовий
            color = rel_ctx.color if rel_ctx.color else base_context.color
            
            child.draw(Context(abs_x, abs_y, color))
        print(f"=== Закінчив малювати '{self.name}' ===\n")

# 6. КЛІЄНТСЬКИЙ КОД (Перевірка роботи)

if __name__ == "__main__":
    print("--- ІНІЦІАЛІЗАЦІЯ ПРИМІТИВІВ ---")
    factory = PrimitiveFactory()

    # Дістаю примітиви з фабрики. Якщо об'єкт вже є, вона поверне кешований.
    p1 = factory.get_point()
    p2 = factory.get_point() # Тут повернеться той самий об'єкт
    
    c_small1 = factory.get_circle(5.0)
    c_small2 = factory.get_circle(5.0) # Знову той самий об'єкт з кешу
    c_large = factory.get_circle(15.0) # Створить новий (бо інший внутрішній стан)
    
    sq1 = factory.get_square(10, 10)

    print(f"\nЗагальна кількість реальних об'єктів у кеші фабрики: {factory.get_pool_size()}")
    print("Перевірка чи точки є одним об'єктом у пам'яті: ", p1 is p2)
    print("Перевірка чи малі кола є одним об'єктом у пам'яті: ", c_small1 is c_small2)

    print("\n--- МАЛЮВАННЯ ВЕКТОРНОГО ЗОБРАЖЕННЯ (COMPOSITE) ---")
    
    house_picture = Picture("Будиночок")
    
    house_picture.add(sq1, Context(0, 0, "синій"))
    
    sq_window = factory.get_square(3, 3) 
    house_picture.add(sq_window, Context(3, 3, "білий"))
    
    house_picture.add(c_large, Context(20, 20, "жовтий"))

    house_picture.add(p1, Context(25, 25, "сріблястий"))
    house_picture.add(p1, Context(30, 28, "сріблястий"))
    house_picture.add(p1, Context(22, 35, "сріблястий"))

    canvas_context = Context(100, 100) 
    house_picture.draw(canvas_context)