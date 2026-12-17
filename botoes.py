from kivy.uix.button import ButtonBehavior
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.boxlayout import BoxLayout


class ImageButton(ButtonBehavior, Image, BoxLayout):
    pass


class LabelButton(ButtonBehavior, Label):
    pass
