import json
import os
import random
from datetime import datetime

from kivy.config import Config

# CONFIGURAÇÃO ESSENCIAL PARA ANDROID
Config.set('kivy', 'keyboard_mode', 'systemanddock')
Config.set('graphics', 'resizable', False)

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle
from kivy.graphics.texture import Texture
from kivy.metrics import dp
from kivy.animation import Animation


ARQUIVO = "tarefas.json"


# CORES
COR_FUNDO = (0.05, 0.07, 0.10, 1)
COR_TOOLBAR = (0.09, 0.12, 0.18, 1)
COR_CARD = (0.12, 0.16, 0.22, 1)
COR_CARD_DONE = (0.16, 0.22, 0.16, 1)

COR_AZUL = (0.25, 0.55, 0.95, 1)
COR_VERMELHO = (0.8, 0.2, 0.2, 1)

COR_TEXTO = (0.92, 0.94, 0.96, 1)

CORES_TAREFAS = [
    (0.25, 0.55, 0.95, 1),
    (0.55, 0.35, 0.95, 1),
    (0.20, 0.75, 0.45, 1),
    (0.95, 0.55, 0.20, 1),
    (0.95, 0.30, 0.40, 1),
    (0.20, 0.70, 0.80, 1),
]


# GRADIENTE
def criar_gradiente(cor):

    cor2 = (
        min(cor[0] + 0.08, 1),
        min(cor[1] + 0.08, 1),
        min(cor[2] + 0.08, 1),
        1
    )

    texture = Texture.create(size=(64, 64), colorfmt='rgba')

    buf = []

    for y in range(64):

        t = y / 63

        r = cor[0] * (1 - t) + cor2[0] * t
        g = cor[1] * (1 - t) + cor2[1] * t
        b = cor[2] * (1 - t) + cor2[2] * t

        for x in range(64):

            buf.extend([
                int(r * 255),
                int(g * 255),
                int(b * 255),
                255
            ])

    texture.blit_buffer(bytes(buf), colorfmt='rgba', bufferfmt='ubyte')

    return texture


# ARQUIVO
def carregar():

    if os.path.exists(ARQUIVO):

        with open(ARQUIVO, "r", encoding="utf-8") as f:

            try:
                return json.load(f)
            except:
                return {}

    return {}


def salvar(dados):

    with open(ARQUIVO, "w", encoding="utf-8") as f:

        json.dump(dados, f, indent=4, ensure_ascii=False)


# BOTÃO
class Botao(Button):

    def __init__(self, cor, **kwargs):

        super().__init__(**kwargs)

        self.size_hint_y = None
        self.height = dp(50)

        self.background_color = (0, 0, 0, 0)

        with self.canvas.before:

            Color(*cor)

            self.rect = RoundedRectangle(radius=[dp(12)])

        self.bind(pos=self.update, size=self.update)

    def update(self, *args):

        self.rect.pos = self.pos
        self.rect.size = self.size


# CARD
class Card(Button):

    def __init__(self, nome, dados, callback):

        super().__init__()

        self.size_hint_y = None
        self.height = dp(80)

        self.background_color = (0, 0, 0, 0)

        cor = dados.get("cor", COR_CARD)

        if dados["concluido"]:
            cor = COR_CARD_DONE

        texture = criar_gradiente(cor)

        with self.canvas.before:

            Color(1, 1, 1, 1)

            self.rect = RoundedRectangle(
                texture=texture,
                radius=[dp(12)]
            )

        self.bind(pos=self.update, size=self.update)

        self.text = f"{nome}\n{dados['data']}"

        self.color = COR_TEXTO

        self.bind(on_press=callback)

        Animation(opacity=1, duration=0.2).start(self)

    def update(self, *args):

        self.rect.pos = self.pos
        self.rect.size = self.size


# TELA PRINCIPAL
class TelaPrincipal(Screen):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        layout = BoxLayout(orientation="vertical")

        # INPUT
        self.input = TextInput(

            hint_text="Nova tarefa",

            size_hint_y=None,

            height=dp(50),

            multiline=False

        )

        layout.add_widget(self.input)

        # LISTA
        scroll = ScrollView()

        self.lista = BoxLayout(

            orientation="vertical",

            size_hint_y=None,

            spacing=dp(10),

            padding=dp(10)

        )

        self.lista.bind(minimum_height=self.lista.setter("height"))

        scroll.add_widget(self.lista)

        layout.add_widget(scroll)

        # BOTÃO
        btn = Botao(

            COR_AZUL,

            text="Adicionar"

        )

        btn.bind(on_press=self.adicionar)

        layout.add_widget(btn)

        self.add_widget(layout)

        self.atualizar()

    def adicionar(self, *args):

        nome = self.input.text.strip()

        if not nome:
            return

        dados = carregar()

        dados[nome] = {

            "texto": "",

            "data": datetime.now().strftime("%d/%m/%Y %H:%M"),

            "concluido": False,

            "cor": random.choice(CORES_TAREFAS)

        }

        salvar(dados)

        self.input.text = ""

        self.atualizar()

    def atualizar(self):

        self.lista.clear_widgets()

        dados = carregar()

        for nome, info in dados.items():

            card = Card(

                nome,

                info,

                lambda x, n=nome: App.get_running_app().abrir_editor(n)

            )

            self.lista.add_widget(card)


# EDITOR
class TelaEditor(Screen):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        layout = BoxLayout(

            orientation="vertical",

            spacing=dp(10),

            padding=dp(10)

        )

        self.editor = TextInput()

        layout.add_widget(self.editor)

        salvar_btn = Botao(COR_AZUL, text="Salvar")

        salvar_btn.bind(on_press=self.salvar)

        layout.add_widget(salvar_btn)

        voltar_btn = Botao(COR_VERMELHO, text="Voltar")

        voltar_btn.bind(on_press=self.voltar)

        layout.add_widget(voltar_btn)

        self.add_widget(layout)

    def carregar(self, nome):

        self.nome = nome

        dados = carregar()

        self.editor.text = dados[nome]["texto"]

    def salvar(self, *args):

        dados = carregar()

        dados[self.nome]["texto"] = self.editor.text

        salvar(dados)

    def voltar(self, *args):

        App.get_running_app().sm.transition = SlideTransition(direction="right")

        App.get_running_app().sm.current = "principal"


# APP
class MeuApp(App):

    def build(self):

        self.sm = ScreenManager()

        self.principal = TelaPrincipal(name="principal")

        self.editor = TelaEditor(name="editor")

        self.sm.add_widget(self.principal)

        self.sm.add_widget(self.editor)

        return self.sm

    def abrir_editor(self, nome):

        self.editor.carregar(nome)

        self.sm.transition = SlideTransition(direction="left")

        self.sm.current = "editor"


MeuApp().run()