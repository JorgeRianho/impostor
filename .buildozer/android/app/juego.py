import random
import os
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARPETA_TEMAS = os.path.join(BASE_DIR, "palabras")  # Carpeta donde estarán los .txt de temas

# ======== FUNCIONES AUXILIARES ========
def obtener_palabra(archivo):
    """Elige una palabra aleatoria desde un archivo de tema"""
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            palabras = [line.strip() for line in f if line.strip()]
        if palabras:
            return random.choice(palabras)
    except FileNotFoundError:
        print(f"⚠️ No se encontró el archivo {archivo}.")
    return "PalabraDesconocida"


def obtener_par_random(archivo):
    """Devuelve (palabra, pista) desde una línea con formato 'palabra - pista'."""
    entrada = obtener_palabra(archivo)
    if " - " in entrada:
        palabra, pista = entrada.split(" - ", 1)
        return palabra.strip(), pista.strip()
    if "-" in entrada:
        palabra, pista = entrada.split("-", 1)
        return palabra.strip(), pista.strip()
    return entrada.strip(), "Sin pista"


# ======== PANTALLAS ========
class PantallaInicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        layout.add_widget(Label(text="EL JUEGO DEL IMPOSTOR", font_size=32))
        boton_jugar = Button(text="Empezar", font_size=24, size_hint=(1, 0.3))
        boton_jugar.bind(on_press=self.ir_a_temas)
        layout.add_widget(boton_jugar)
        self.add_widget(layout)

    def ir_a_temas(self, instance):
        self.manager.current = "temas"


class PantallaTemas(Screen):
    """Pantalla para elegir el archivo de tema"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        self.add_widget(self.layout)

    def on_enter(self):
        # Limpiar layout
        self.layout.clear_widgets()
        self.layout.add_widget(Label(text="Selecciona un tema:", font_size=28))

        # Listar todos los .txt en la carpeta de temas
        try:
            temas = [f for f in os.listdir(CARPETA_TEMAS) if f.endswith(".txt")]
        except FileNotFoundError:
            self.layout.add_widget(Label(text=f"No se encontró la carpeta: {CARPETA_TEMAS}", font_size=20))
            return

        if not temas:
            self.layout.add_widget(Label(text="No hay archivos de tema disponibles.", font_size=24))
            return

        for tema in temas:
            boton = Button(text=tema.replace(".txt", ""), font_size=24, size_hint=(1, 0.2))
            boton.bind(on_press=lambda x, t=tema: self.elegir_tema(t))
            self.layout.add_widget(boton)

    def elegir_tema(self, tema):
        # Guardar tema elegido en pantalla de mostrar
        self.manager.get_screen("mostrar").archivo_tema = os.path.join(CARPETA_TEMAS, tema)
        self.manager.current = "jugadores"


class PantallaJugadores(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        self.layout.add_widget(Label(text="Número de jugadores:", font_size=24))
        self.input_num = TextInput(
            text="4",
            multiline=False,
            input_filter="int",
            font_size=24,
            size_hint=(0.25, 0.14),
            halign="center"
        )
        self.layout.add_widget(self.input_num)

        self.layout.add_widget(Label(text="Número de impostores:", font_size=24))
        self.input_impostores = TextInput(
            text="1",
            multiline=False,
            input_filter="int",
            font_size=24,
            size_hint=(0.25, 0.14),
            halign="center"
        )
        self.layout.add_widget(self.input_impostores)

        boton_generar = Button(text="Configurar nombres", font_size=22, size_hint=(1, 0.18))
        boton_generar.bind(on_press=self.configurar_nombres)
        self.layout.add_widget(boton_generar)

        self.mensaje = Label(text="", font_size=20, size_hint=(1, 0.12))
        self.layout.add_widget(self.mensaje)

        self.scroll = ScrollView(size_hint=(1, 0.45))
        self.nombres_layout = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.nombres_layout.bind(minimum_height=self.nombres_layout.setter("height"))
        self.scroll.add_widget(self.nombres_layout)
        self.layout.add_widget(self.scroll)

        boton_ok = Button(text="Empezar reparto", font_size=24, size_hint=(1, 0.2))
        boton_ok.bind(on_press=self.empezar_juego)
        self.layout.add_widget(boton_ok)

        self.inputs_nombres = []
        self.add_widget(self.layout)
        self.configurar_nombres()

    def configurar_nombres(self, instance=None):
        texto_num = self.input_num.text.strip()
        if not texto_num:
            self.mensaje.text = "Indica cuántos jugadores hay."
            return

        num = int(texto_num)
        if num < 3:
            self.mensaje.text = "El mínimo recomendado es 3 jugadores."
            return

        self.mensaje.text = f"Escribe los nombres de {num} jugadores."
        self.nombres_layout.clear_widgets()
        self.inputs_nombres = []

        for i in range(1, num + 1):
            entrada = TextInput(
                hint_text=f"Jugador {i}",
                multiline=False,
                font_size=20,
                size_hint_y=None,
                height=48
            )
            self.inputs_nombres.append(entrada)
            self.nombres_layout.add_widget(entrada)

    def empezar_juego(self, instance):
        if not self.inputs_nombres:
            self.configurar_nombres()
            if not self.inputs_nombres:
                return

        nombres = []
        for i, entrada in enumerate(self.inputs_nombres, start=1):
            nombre = entrada.text.strip()
            nombres.append(nombre if nombre else f"Jugador {i}")

        texto_impostores = self.input_impostores.text.strip()
        num_impostores = int(texto_impostores) if texto_impostores else 1
        if num_impostores < 1:
            self.mensaje.text = "Debe haber al menos 1 impostor."
            return
        if num_impostores >= len(nombres):
            self.mensaje.text = "El número de impostores debe ser menor al de jugadores."
            return

        self.manager.get_screen("mostrar").iniciar_juego(nombres, num_impostores)
        self.manager.current = "mostrar"


class PantallaMostrar(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        self.label_info = Label(text="", font_size=28)
        self.layout.add_widget(self.label_info)
        self.boton_siguiente = Button(text="Mostrar siguiente", font_size=24)
        self.boton_siguiente.bind(on_press=self.mostrar_siguiente)
        self.layout.add_widget(self.boton_siguiente)
        self.add_widget(self.layout)
        self.archivo_tema = None

    def iniciar_juego(self, nombres_jugadores, num_impostores=1):
        if not self.archivo_tema:
            try:
                temas = [f for f in os.listdir(CARPETA_TEMAS) if f.endswith(".txt")]
            except FileNotFoundError:
                temas = []
            if temas:
                self.archivo_tema = os.path.join(CARPETA_TEMAS, temas[0])  # fallback
            else:
                self.archivo_tema = ""

        self.nombres_jugadores = nombres_jugadores
        self.num_jugadores = len(nombres_jugadores)
        nombre_tema = os.path.basename(self.archivo_tema).lower()
        self.modo_random = nombre_tema == "random.txt"
        if self.modo_random:
            self.palabra, self.pista = obtener_par_random(self.archivo_tema)
        else:
            self.palabra = obtener_palabra(self.archivo_tema)
            self.pista = ""
        self.impostores = set(random.sample(range(self.num_jugadores), num_impostores))
        self.actual = 0
        self.mostrando_rol = False
        self.label_info.text = f"{self.nombres_jugadores[self.actual]}, toca para ver tu palabra."
        self.boton_siguiente.text = "Mostrar"

    def mostrar_siguiente(self, instance):
        if not self.mostrando_rol:
            if self.actual in self.impostores:
                if self.modo_random:
                    self.label_info.text = f"Eres impostor, tu pista es: {self.pista}"
                else:
                    self.label_info.text = "Eres el IMPOSTOR 😈"
            else:
                self.label_info.text = f"Tu palabra es: {self.palabra}"
            self.boton_siguiente.text = "Ocultar"
            self.mostrando_rol = True
        else:
            self.actual += 1
            if self.actual > self.num_jugadores:
                self.manager.current = "fin"
            elif self.actual == self.num_jugadores:
                self.manager.current = "fin"
            else:
                self.label_info.text = f"{self.nombres_jugadores[self.actual]}, toca para ver tu palabra."
                self.boton_siguiente.text = "Mostrar"
                self.mostrando_rol = False


class PantallaFin(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        layout.add_widget(Label(text="Fin del reparto 🎉", font_size=32))
        boton_inicio = Button(text="Volver al inicio", font_size=24)
        boton_inicio.bind(on_press=self.ir_a_inicio)
        layout.add_widget(boton_inicio)
        self.add_widget(layout)

    def ir_a_inicio(self, instance):
        self.manager.current = "inicio"


# ======== APLICACIÓN PRINCIPAL ========
class JuegoImpostorApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(PantallaInicio(name="inicio"))
        sm.add_widget(PantallaTemas(name="temas"))
        sm.add_widget(PantallaJugadores(name="jugadores"))
        sm.add_widget(PantallaMostrar(name="mostrar"))
        sm.add_widget(PantallaFin(name="fin"))
        return sm


if __name__ == "__main__":
    JuegoImpostorApp().run()
