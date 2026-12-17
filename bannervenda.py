from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import Color, Rectangle


class BannerVenda(GridLayout):
    def __init__(self, **kwargs):
        self.rows = 1
        super().__init__()

        with self.canvas:
            Color(rgb=(0, 0, 0, 1))
            self.rec = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.att, size=self.att)

        foto_cliente = kwargs['foto_cliente']
        cliente = kwargs['cliente']
        foto_produto = kwargs['foto_produto']
        produto = kwargs['produto']
        data = kwargs['data']
        quantidade = kwargs['quantidade']
        unidade = kwargs['unidade']
        preco = kwargs['preco']

        esquerda = FloatLayout()
        foto_cliente_esq = Image(source=f'icones/fotos_clientes/{foto_cliente}', pos_hint={"right": 0.9, "top": 0.95}, size_hint=(0.9, 0.75))
        label_cliente = Label(text=f"{cliente}", pos_hint={"right": 0.9, "top": 0.2}, size_hint=(0.9, 0.2))
        esquerda.add_widget(label_cliente)
        esquerda.add_widget(foto_cliente_esq)

        meio = FloatLayout()
        foto_produto_esq = Image(source=f'icones/fotos_produtos/{foto_produto}', pos_hint={"right": 0.9, "top": 0.95}, size_hint=(0.9, 0.75))
        label_produto = Label(text=f"{produto}", pos_hint={"right": 0.9, "top": 0.2}, size_hint=(0.9, 0.2))
        meio.add_widget(foto_produto_esq)
        meio.add_widget(label_produto)

        direita = FloatLayout()
        label_data = Label(text=f"Data: {data}", pos_hint={"right": 0.9, "top": 0.9}, size_hint=(0.9, 0.3))
        label_preco = Label(text=f"Preço: R${preco}", pos_hint={"right": 0.9, "top": 0.6}, size_hint=(0.9, 0.3))
        label_quantidade = Label(text=f"{quantidade}{unidade}", pos_hint={"right": 0.9, "top": 0.3}, size_hint=(0.9, 0.3))
        direita.add_widget(label_data)
        direita.add_widget(label_preco)
        direita.add_widget(label_quantidade)

        self.add_widget(esquerda)
        self.add_widget(meio)
        self.add_widget(direita)

    def att(self, *args):
        self.rec.pos = self.pos
        self.rec.size = self.size
