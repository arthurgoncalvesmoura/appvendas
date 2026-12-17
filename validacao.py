import requests
from kivy.app import App


class Validacao:
    API_KEY = "AIzaSyCyjaURsCOV6iZjoEHt-VVD38HkUuYMohI"

    def criar_conta(self, email, senha):
        info = {"email": email,
                "password": senha,
                "returnSecureToken": True}
        req = requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={self.__class__.API_KEY}", data=info)
        req_dic = req.json()
        meu_aplicativo = App.get_running_app()
        if req.ok:
            id_token = req_dic['idToken']
            refreshtoken = req_dic['refreshToken']
            localid = req_dic['localId']

            meu_aplicativo.id_token = id_token
            meu_aplicativo.local_id = localid
            meu_aplicativo.avatar = "foto1.png"
            #id proximo vendedor
            req = requests.get(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/id_proximo_vendedor.json?auth={id_token}")
            id_vendedor = req.json()

            info = f'{{"avatar": "foto1.png", "equipe": "", "id_vendedor": "{id_vendedor}", "total_vendas": "0", "vendas": ""}}'
            req_firebase = requests.patch(f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/{localid}.json?auth={id_token}", data=info)

            id_vendedor = f'{{"id_proximo_vendedor": "{int(id_vendedor) + 1}"}}'
            req_atualiza = requests.patch(
                f"https://aplicativosvendashash-e7c0d-default-rtdb.firebaseio.com/.json?auth={id_token}", data=id_vendedor)
            # salvando o refreshtoken
            with open("refreshtoken.txt", "w") as arquivo:
                arquivo.write(refreshtoken)
            meu_aplicativo.carregar_foto_usuario()
            meu_aplicativo.carregar_fotos_perfil()
            meu_aplicativo.carregar_equipe()
            meu_aplicativo.inserir_id_unico()
            meu_aplicativo.mudar_tela("homepage")
        else:
            mensagem = req_dic['error']['message']
            meu_aplicativo.root.ids['loginpage'].ids['status_login'].text = f"{mensagem}"

    def fazer_login(self, email, senha):
        info = {"email": email,
                "password": senha,
                "returnSecureToken": True}
        req = requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={self.__class__.API_KEY}",
                            data=info)
        req_dic = req.json()
        meu_aplicativo = App.get_running_app()
        if req.ok:
            id_token = req_dic['idToken']
            refreshtoken = req_dic['refreshToken']
            localid = req_dic['localId']
            with open("refreshtoken.txt", "w") as arquivo:
                arquivo.write(refreshtoken)
            meu_aplicativo.mudar_tela("homepage")
        else:
            mensagem = req_dic['error']['message']
            meu_aplicativo.root.ids['loginpage'].ids['status_login'].text = f"{mensagem}"

    def trocar_refreshtoken(self, refreshtoken):
        info = {"grant_type": "refresh_token",
                "refresh_token": refreshtoken}
        req = requests.post(f"https://securetoken.googleapis.com/v1/token?key={self.__class__.API_KEY}", data=info)
        req_dic = req.json()
        id_token = req_dic['id_token']
        local_id = req_dic['user_id']
        return local_id, id_token
