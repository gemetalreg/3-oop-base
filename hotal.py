from datetime import date

class Room:
    """Базовый класс для гостиничного номера."""

    def __init__(self, number: int, base_price: float):
        self.number = number
        self.base_price = base_price

    def get_price(self, days: int) -> float:
        return self.base_price * days

    def __str__(self) -> str:
        return f"Обычный номер №{self.number} ({self.base_price} руб./ночь)"


class LuxuryRoom(Room):
    """Класс номера Люкс с мультипликатором цены."""

    def __init__(self, number: int, base_price: float, price_multiplier: float = 1.5):
        super().__init__(number, base_price)
        self.price_multiplier = price_multiplier

    def get_price(self, days: int) -> float:
        return super().get_price(days) * self.price_multiplier

    def __str__(self) -> str:
        final_price = self.base_price * self.price_multiplier
        return f"Люкс №{self.number} ({final_price} руб./ночь, коэф. {self.price_multiplier})"


class Booking:
    """Класс бронирования номера на определённые даты."""

    def __init__(self, guest_name: str, room: Room, check_in: date, check_out: date):
        if check_in >= check_out:
            raise ValueError("Дата выезда должна быть позже даты заезда.")

        self.guest_name = guest_name
        self.room = room
        self.check_in = check_in
        self.check_out = check_out
        self.is_cancelled = False

    def cancel(self) -> None:
        self.is_cancelled = True

    @property
    def total_price(self) -> float:
        days = (self.check_out - self.check_in).days
        return self.room.get_price(days)

    def overlaps_with(self, check_in: date, check_out: date) -> bool:
        """Проверяет, пересекаются ли даты бронирования с заданным интервалом."""
        if self.is_cancelled:
            return False
        return self.check_in < check_out and check_in < self.check_out

    def __str__(self) -> str:
        status = "ОТМЕНЕНО" if self.is_cancelled else "Активно"
        return (
            f"Бронь [{status}]: Гость {self.guest_name} | {self.room} | "
            f"с {self.check_in} по {self.check_out} | Итого: {self.total_price} руб."
        )


class Hotel:
    """Класс отеля, управляющий номерами и бронированиями."""

    def __init__(self, name: str):
        self.name = name
        self.rooms: list[Room] = []
        self.bookings: list[Booking] = []

    def add_room(self, room: Room) -> None:
        if any(room.number == r.number for r in self.rooms):
            raise ValueError("Комната с таким номером уже существует")
        self.rooms.append(room)

    def get_available_rooms(self, check_in: date, check_out: date) -> list[Room]:
        """Возвращает список номеров, свободных на заданные даты."""
        if check_in >= check_out:
            raise ValueError("Дата выезда должна быть позже даты заезда.")

        available = []
        for room in self.rooms:
            # Номер доступен, если по нему нет активных пересекающихся броней
            is_occupied = any(
                b.room == room and b.overlaps_with(check_in, check_out)
                for b in self.bookings
            )
            if not is_occupied:
                available.append(room)
        return available

    def book_room(
        self, guest_name: str, room_number: int, check_in: date, check_out: date
    ) -> Booking | None:
        """Бронирует номер, если он существует и свободен."""
        available_rooms = self.get_available_rooms(check_in, check_out)
        target_room = next(
            (r for r in available_rooms if r.number == room_number), None
        )

        if not target_room:
            print(
                f"Ошибка: Номер №{room_number} недоступен на выбранные даты или не существует."
            )
            return None

        booking = Booking(guest_name, target_room, check_in, check_out)
        self.bookings.append(booking)
        print(f"Успешно: {booking}")
        return booking

    def cancel_booking(self, booking: Booking) -> None:
        """Отменяет существующее бронирование."""
        if booking in self.bookings and not booking.is_cancelled:
            booking.cancel()
            print(
                f"Бронирование для {booking.guest_name} (номер №{booking.room.number}) отменено."
            )
        else:
            print("Ошибка: Бронирование не найдено или уже отменено.")

    def show_booked_rooms(self) -> None:
        """Выводит все активные бронирования."""
        active_bookings = [b for b in self.bookings if not b.is_cancelled]
        if not active_bookings:
            print("Активных бронирований нет.")
            return

        print(f"\n--- Забронированные номера в отеле '{self.name}' ---")
        for b in active_bookings:
            print(b)
        print("-" * 50)
