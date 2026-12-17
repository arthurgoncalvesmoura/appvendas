from kivy.app import App
from kivy.lang.builder import Builder
from telas import *
from botoes import *
from bannervenda import BannerVenda
import requests
import certifi
import os
from functools import partial
from validacao import *
from bannervendedor import *
from datetime import date

os.environ["SSL_CERT_FILE"] = certifi.where()

GUI = Builder.load_file("main.kv")



class MyApp(App):
    validacao = Validacao()
    data = date.today().strftime("%d/%m/%Y")
    cliente = None
    foto_cliente = None
    produto = None
    foto_produto = None
    unidade = None

    def build(self):
        return GUI

    def on_start(self):
        try:

            with open("refreshtoken.txt", "r") as arquivo:
                refreshtoken = arquivo.read()

            local_id, id_token = self.__class__.validacao.trocar_refreshtoken(refreshtoken)

            self.local_id = local_id
            self.id_token = id_token
            self.atualizar_total_vendas()
            self.inserir_id_unico()
            self.atualizar_data()


            try:
                requisicao = requests.get(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")
                self.avatar = requisicao.json()['avatar']
                try:
                    vendas = list(requisicao.json()['vendas'].values())
                    for venda in vendas:
                        banner = BannerVenda(foto_cliente=venda['foto_cliente'], cliente=venda['cliente'],
                                             foto_produto=venda['foto_produto'], produto=venda['produto'],
                                             data=venda['data'], quantidade=venda['quantidade'], unidade=venda['unidade'],
                                             preco=venda['preco'])
                        lista_vendas = self.root.ids['homepage'].ids['lista_vendas']
                        lista_vendas.add_widget(banner)

                except:
                    pass
            except:
                pass
            self.carregar_fotos_perfil()
            self.carregar_foto_usuario()
            self.carregar_equipe()
            self.mudar_tela("homepage")

        except:
            pass


    def mudar_tela(self, id_tela):
        gerenciador_telas = self.root.ids['screen_manager']
        gerenciador_telas.current = id_tela

    def atualizar_total_vendas(self):
        total_vendas = requests.get(
            f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")
        total_vendas = total_vendas.json()['total_vendas']
        total_vendas = f"{total_vendas}".replace(',', '.').replace('00', '0')

        juncao = ''
        cont = 0
        for elemento in total_vendas.split('.'):
            cont += 1
            if cont != len(total_vendas.split('.')):
                juncao += f"{elemento}"
            else:
                juncao += f".{elemento}"
        total_vendas = juncao
        total_vendas = float(total_vendas)
        total_vendas = f"{total_vendas:_.2f}".replace(".", ",").replace("_", ".")

        self.root.ids['homepage'].ids['total_vendas'].text = f"Total de Vendas: R${total_vendas}"

    def carregar_fotos_perfil(self):
        fotos_perfil = os.listdir("icones/fotos_perfil")
        lista_foto_perfil = self.root.ids['fotoperfilpage'].ids['lista_foto_perfil']
        for foto in fotos_perfil:
            f = ImageButton(source=f"icones/fotos_perfil/{foto}", on_release=partial(self.clicar_foto_perfil, foto))
            lista_foto_perfil.add_widget(f)

    def carregar_foto_usuario(self):
        foto_perfil = self.root.ids['foto_perfil']
        foto_perfil.source = f"icones/fotos_perfil/{self.avatar}"

    def clicar_foto_perfil(self, foto, *args):
        info = f'{{"avatar": "{foto}"}}'
        req_firebase = requests.patch(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}",
                                      data=info)
        self.atualizar_foto_usuario(foto)

    def atualizar_foto_usuario(self, foto='foto1.png'):
        self.root.ids['foto_perfil'].source = f"icones/fotos_perfil/{foto}"

    def inserir_id_unico(self):
        requisicao = requests.get(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")
        req_dic = requisicao.json()['id_vendedor']
        self.root.ids['ajustespage'].ids['id_unico_usuario'].text = f"Seu ID Único: {req_dic}"

    def carregar_equipe(self):
        requisicao = requests.get(
            f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")
        equipe = requisicao.json()['equipe']
        equipe = equipe.split(',')
        self.equipe = [m for m in equipe if m != '']
        for vendedor in self.equipe:
            requisicao = requests.get(f'https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/.json?orderBy="id_vendedor"&equalTo="{vendedor}"')
            v = list(requisicao.json().values())[0]
            foto_vendedor = v['avatar']
            id_vendedor = v['id_vendedor']
            total_vendas = v['total_vendas']

            banner = BannerVendedor(foto_vendedor=foto_vendedor, id_vendedor=id_vendedor, total_vendas=total_vendas)
            self.root.ids['vendedorespage'].ids['lista_vendedores'].add_widget(banner)

    def atualizar_data(self):
        self.root.ids['adicionarvendaspage'].ids['data_vendas'].text = f"Data: {self.__class__.data}"

    def adicionar_vendedor(self, id_vendedor):
        adicionar_vendedor = self.root.ids['adicionarvendedorpage'].ids['adicionar_vendedor']
        requisicao = requests.get(
            f'https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/.json?orderBy="id_vendedor"&equalTo="{id_vendedor}"')
        lista_vendedores = self.root.ids['vendedorespage'].ids['lista_vendedores']
        for elemento in list(lista_vendedores.children):
            lista_vendedores.remove_widget(elemento)

        if requisicao.json() == {}:
            adicionar_vendedor.text = "ID de vendedor inválido"
        else:
            if id_vendedor in self.equipe:
                adicionar_vendedor.text = "Vendedor já faz parte da sua equipe"
            else:
                requisicao = requests.get(
                    f'https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}')

                equipe = requisicao.json()['equipe']
                nova_equipe = equipe + f",{id_vendedor}"
                info = f'{{"equipe": "{nova_equipe}"}}'
                requisicao = requests.patch(
                    f'https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}', data=info)
                self.carregar_equipe()
                adicionar_vendedor.text = "Vendedor adicionado com sucesso"

    def adicionar_clientes(self):
        self.normalizar_cores()
        clientes = os.listdir('icones/fotos_clientes')
        produtos = os.listdir("icones/fotos_produtos")
        opcao_produtos = self.root.ids['adicionarvendaspage'].ids['opcao_produtos']
        opcao_clientes = self.root.ids['adicionarvendaspage'].ids['opcao_clientes']
        for elemento in list(opcao_clientes.children):
            opcao_clientes.remove_widget(elemento)

        for elemento in list(opcao_produtos.children):
            opcao_produtos.remove_widget(elemento)

        for cliente in clientes:
            foto_cliente = ImageButton(source=f'icones/fotos_clientes/{cliente}', on_release=partial(self.selecionar_cliente, cliente))
            nome_cliente = cliente.replace(".png", "").capitalize()
            nome_cliente = LabelButton(text=f'{nome_cliente}', on_release=partial(self.selecionar_cliente, cliente))
            opcao_clientes.add_widget(foto_cliente)
            opcao_clientes.add_widget(nome_cliente)

        for produto in produtos:
            foto_produto = ImageButton(source=f'icones/fotos_produtos/{produto}', on_release=partial(self.selecionar_produto, produto))
            nome_produto = produto.replace(".png", "").capitalize()
            nome_produto = LabelButton(text=f'{nome_produto}', on_release=partial(self.selecionar_produto, produto))
            opcao_produtos.add_widget(foto_produto)
            opcao_produtos.add_widget(nome_produto)

    def selecionar_cliente(self, cliente, *args):
        opcao_vendas = self.root.ids['adicionarvendaspage'].ids['opcao_clientes']
        self.foto_cliente = cliente
        for item in list(opcao_vendas.children):
            try:
                texto_cliente = item.text
                texto = item.text.lower() + ".png"
                if cliente == texto:
                    self.cliente = texto_cliente
                    item.color = (0, 0, 1, 1)
                    item.bold = True
                else:
                    item.color = (1, 1, 1, 1)
            except:
                pass

    def selecionar_produto(self, produto, *args):
        opcao_produtos = self.root.ids['adicionarvendaspage'].ids['opcao_produtos']
        self.foto_produto = produto
        for item in list(opcao_produtos.children):
            try:
                texto_produto = item.text
                texto = item.text.lower() + ".png"
                if produto == texto:
                    self.produto = texto_produto
                    item.color = (0, 0, 1, 1)
                    item.bold = True
                else:
                    item.color = (1, 1, 1, 1)
            except:
                pass

    def normalizar_cores(self):
        self.root.ids['adicionarvendaspage'].ids['selecionar_cliente'].color = (1, 1, 1, 1)

        self.root.ids['adicionarvendaspage'].ids['selecionar_cliente'].color = (1, 1, 1, 1)

        self.root.ids['adicionarvendaspage'].ids['selecionar_produto'].color = (1, 1, 1, 1)

        self.root.ids['adicionarvendaspage'].ids['selecionar_produto'].color = (1, 1, 1, 1)

        opcao_unidades = self.root.ids['adicionarvendaspage'].ids['opcao_unidades']
        for label in list(opcao_unidades.children):
            label.color = (1, 1, 1, 1)

        self.root.ids['adicionarvendaspage'].ids['preco_input'].color = (1, 1, 1, 1)

        self.root.ids['adicionarvendaspage'].ids['quantidade_input'].color = (1, 1, 1, 1)

    def selecionar_unidades(self, unidade):
        opcao_unidades = self.root.ids['adicionarvendaspage'].ids['opcao_unidades']
        self.unidade = unidade
        for item in list(opcao_unidades.children):
            if item.text == unidade:
                item.color = (0, 0, 1, 1)
                item.bold = True
            else:
                item.color = (1, 1, 1, 1)

    def adicionar_venda(self, preco="", quantidade=""):
        cliente = self.cliente
        foto_cliente = self.foto_cliente
        produto = self.produto
        foto_produto = self.foto_produto
        data = self.__class__.data
        unidade = self.unidade
        if not cliente:
            self.root.ids['adicionarvendaspage'].ids['selecionar_cliente'].color = (1, 0, 0, 1)
        if not foto_cliente:
            self.root.ids['adicionarvendaspage'].ids['selecionar_cliente'].color = (1, 0, 0, 1)
        if not produto:
            self.root.ids['adicionarvendaspage'].ids['selecionar_produto'].color = (1, 0, 0, 1)
        if not foto_produto:
            self.root.ids['adicionarvendaspage'].ids['selecionar_produto'].color = (1, 0, 0, 1)
        if not unidade:
            opcao_unidades = self.root.ids['adicionarvendaspage'].ids['opcao_unidades']
            for label in list(opcao_unidades.children):
                label.color = (1, 0, 0, 1)

        if preco.isnumeric() == False:
            self.root.ids['adicionarvendaspage'].ids['preco_label'].color = (1, 0, 0, 1)

        if quantidade.isnumeric() == False:
            self.root.ids['adicionarvendaspage'].ids['quantidade_label'].color = (1, 0, 0, 1)

        if cliente and foto_cliente and produto and foto_produto and unidade and preco.isnumeric() and quantidade.isnumeric():
            preco_total = float(preco) * float(quantidade)
            req_adicional = requests.get(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")
            req_adicional_dic = req_adicional.json()
            adicional = req_adicional_dic['total_vendas'].replace(',', '.').replace('00', '0')
            juncao = ''
            cont = 0
            for elemento in adicional.split('.'):
                cont += 1
                if cont != len(adicional.split('.')):
                    juncao += f"{elemento}"
                else:
                    juncao += f".{elemento}"
            total_vendas = juncao
            total_vendas = float(total_vendas)
            preco_adicional = total_vendas + preco_total
            preco_adicional = f"{preco_adicional:_.2f}".replace(".", ",").replace("_", ".")
            info = f'{{"total_vendas": "{preco_adicional}"}}'

            requisicao = requests.patch(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}", data=info)
            info = f'{{"cliente": "{cliente}", "data": "{data}", "foto_cliente": "{foto_cliente}", "foto_produto": "{foto_produto}", "preco": "{preco}","produto": "{produto}", "quantidade": "{quantidade}", "unidade": "{unidade}"}}'
            req = requests.post(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}/vendas.json?auth={self.id_token}", data=info)
            self.atualizar_total_vendas()
            requisicao = requests.get(
                f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{self.local_id}.json?auth={self.id_token}")

            self.avatar = requisicao.json()['avatar']

            banner = BannerVenda(foto_cliente=foto_cliente, cliente=cliente,
                                 foto_produto=foto_produto, produto=produto,
                                 data=data, quantidade=quantidade, unidade=unidade,
                                 preco=preco)
            lista_vendas = self.root.ids['homepage'].ids['lista_vendas']
            screen_manager = self.root.ids['screen_manager']
            screen_manager.transition.direction = 'right'
            screen_manager.current = 'homepage'

            lista_vendas.add_widget(banner)
            self.root.ids['adicionarvendaspage'].ids['preco_input'].text = ""
            self.root.ids['adicionarvendaspage'].ids['quantidade_input'].text = ""

    def carregar_todas_vendas(self):
        lista_vendas = self.root.ids['todasvendaspage'].ids['lista_vendas']
        total_empresa = 0
        foto = self.root.ids['foto_perfil']
        foto.source = "icones/Kivy_logo.png"
        for v in list(lista_vendas.children):
            lista_vendas.remove_widget(v)
        requisicao = requests.get('https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/.json?orderBy="id_vendedor"')
        for venda in list(requisicao.json().values()):
            try:
                vendas = list(venda['vendas'].values())
                for v in vendas:
                    banner = BannerVenda(foto_cliente=v['foto_cliente'], cliente=v['cliente'],
                                         foto_produto=v['foto_produto'], produto=v['produto'],
                                         data=v['data'], quantidade=v['quantidade'],
                                         unidade=v['unidade'],
                                         preco=v['preco'])
                    total_empresa += float(v['preco']) * float(v['quantidade'])
                    lista_vendas.add_widget(banner)
            except:
                pass
        total_empresa = f"{total_empresa:_.2f}".replace(".", ",").replace("_", ".")
        self.root.ids['todasvendaspage'].ids['total_vendas_empresa'].text = f"Total de Vendas: R${total_empresa}"

    def carregar_vendas_vendedor(self, id_vendedor, *args):
        outras_vendas = self.root.ids['outrovendedorpage'].ids['outras_vendas']
        for elemento in list(outras_vendas.children):
            outras_vendas.remove_widget(elemento)
        requisicao = requests.get(
            f'https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/.json?orderBy="id_vendedor"&equalTo="{id_vendedor}"')
        v = list(requisicao.json().values())[0]
        total_vendas = v['total_vendas']
        self.root.ids['outrovendedorpage'].ids['total_outro'].text = f"Total de Vendas: R${total_vendas}"
        for venda in list(requisicao.json().values()):
            try:
                vendas = list(venda['vendas'].values())
                for v in vendas:
                    banner = BannerVenda(foto_cliente=v['foto_cliente'], cliente=v['cliente'],
                                         foto_produto=v['foto_produto'], produto=v['produto'],
                                         data=v['data'], quantidade=v['quantidade'],
                                         unidade=v['unidade'],
                                         preco=v['preco'])

                    outras_vendas.add_widget(banner)
            except:
                pass
        foto_perfil = list(requisicao.json().values())[0]['avatar']
        self.root.ids['foto_perfil'].source = f"icones/fotos_perfil/{foto_perfil}"
        screen_manager = self.root.ids['screen_manager']
        screen_manager.transition.direction = 'left'
        screen_manager.current = 'outrovendedorpage'

    def organiza_ambiente(self):
        self.root.ids['adicionarvendedorpage'].ids['id_outro_vendedor'].text = ""
        self.root.ids['adicionarvendedorpage'].ids['adicionar_vendedor'].text = ""

MyApp().run()
