from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from botoes import LabelButton, ImageButton
from kivy.graphics import Color, Rectangle
from functools import partial
from kivy.app import App


class BannerVendedor(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__()
        with self.canvas:
            Color(rgb=(0, 0, 0, 1))
            self.rec = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.att, size=self.att)
        meu_app = App.get_running_app()
        foto_vendedor = kwargs['foto_vendedor']
        id_vendedor = kwargs['id_vendedor']
        total_vendas = kwargs['total_vendas']

        esc = GridLayout(pos_hint={"right": 0.35, "top": 0.95}, size_hint=(0.3, 0.9))
        esc.rows = 1
        foto_vendedor = ImageButton(source=f'icones/fotos_perfil/{foto_vendedor}', on_release=partial(meu_app.carregar_vendas_vendedor, id_vendedor))
        esc.add_widget(foto_vendedor)

        dir = GridLayout(pos_hint={"right": 1, "top": 0.9}, size_hint=(0.7, 0.9))
        dir.cols = 1
        id = LabelButton(text=f'ID Vendedor: {id_vendedor}', on_release=partial(meu_app.carregar_vendas_vendedor, id_vendedor))
        tot = LabelButton(text=f'Total Vendas: R${total_vendas}', on_release=partial(meu_app.carregar_vendas_vendedor, id_vendedor))
        dir.add_widget(id)
        dir.add_widget(tot)
        self.add_widget(esc)
        self.add_widget(dir)

    def att(self, *args):
        self.rec.pos = self.pos
        self.rec.size = self.size
