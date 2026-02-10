import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QLineEdit, QLabel, \
    QGraphicsView, QGraphicsScene
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
import requests
from io import BytesIO


class YandexStaticMapApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Статическая Карта Яндекс")
        self.setGeometry(100, 100, 1000, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        input_layout = QVBoxLayout()

        self.lat_input = QLineEdit()
        self.lat_input.setPlaceholderText("Широта (например, 55.7558)")
        input_layout.addWidget(QLabel("Широта:"))
        input_layout.addWidget(self.lat_input)

        self.lon_input = QLineEdit()
        self.lon_input.setPlaceholderText("Долгота (например, 37.6176)")
        input_layout.addWidget(QLabel("Долгота:"))
        input_layout.addWidget(self.lon_input)

        layout.addLayout(input_layout)

        update_button = QPushButton("Обновить карту")
        update_button.clicked.connect(self.update_map)
        layout.addWidget(update_button)

        self.graphics_view = QGraphicsView()
        self.graphics_view.installEventFilter(self)
        self.scene = QGraphicsScene()
        self.graphics_view.setScene(self.scene)
        layout.addWidget(self.graphics_view)

        self.current_lat = 55.7558
        self.current_lon = 37.6176
        self.current_zoom = 10

        self.min_zoom = 1
        self.max_zoom = 17

        self.load_map()

    def change_zoom(self, increase):
        if increase:
            new_zoom = min(self.current_zoom + 1, self.max_zoom)
        else:
            new_zoom = max(self.current_zoom - 1, self.min_zoom)

        if new_zoom != self.current_zoom:
            self.current_zoom = new_zoom
            self.update_inputs_and_map()

    def update_inputs_and_map(self):
        self.lat_input.setText(f"{self.current_lat:.6f}")
        self.lon_input.setText(f"{self.current_lon:.6f}")
        self.load_map()

    def load_map(self):
        # Рассчитываем spn в зависимости от зума
        base_delta = 0.016457
        zoom_factor = 2 ** (self.current_zoom - 10)
        delta1 = base_delta / zoom_factor
        delta2 = delta1 * 0.376  # Соотношение сторон

        ll = f"{self.current_lon},{self.current_lat}"
        params = {
            'll': ll,
            'spn': f"{delta1},{delta2}",
            'apikey': 'f3a0fe3a-b07e-4840-a1da-06f18b2ddf13'
        }

        api_server = "https://static-maps.yandex.ru/v1"
        try:
            response = requests.get(api_server, params=params)
            response.raise_for_status()

            image_data = BytesIO(response.content)
            pixmap = QPixmap()
            pixmap.loadFromData(image_data.getvalue())

            self.scene.clear()
            self.scene.addPixmap(pixmap)
            self.graphics_view.setSceneRect(0, 0, pixmap.width(), pixmap.height())
        except Exception as e:
            print(f"Ошибка загрузки карты: {e}")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_F:
            self.current_zoom += 1
            print(self.current_zoom)
            self.load_map()
        if event.key() == Qt.Key.Key_G:
            self.current_zoom -= 1
            print(self.current_zoom)
            self.load_map()
        if event.key() == Qt.Key.Key_W:
            self.current_lat += 0.001
            self.load_map()
        if event.key() == Qt.Key.Key_S:
            self.current_lat -= 0.001
            self.load_map()
        if event.key() == Qt.Key.Key_D:
            self.current_lon += 0.001
            self.load_map()
        if event.key() == Qt.Key.Key_A:
            self.current_lon -= 0.001
            self.load_map()

    def update_map(self):
        try:
            lat = float(self.lat_input.text()) if self.lat_input.text() else self.current_lat
            lon = float(self.lon_input.text()) if self.lon_input.text() else self.current_lon

            self.current_lat = lat
            self.current_lon = lon

            self.update_inputs_and_map()
        except ValueError:
            pass


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = YandexStaticMapApp()
    window.show()
    sys.exit(app.exec())
