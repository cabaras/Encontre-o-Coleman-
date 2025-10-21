import random
import time
from pyodide.ffi import create_proxy
from js import document, setTimeout, setInterval, clearInterval

# --- Configurações e Variáveis Globais ---
NUM_COPOS = 6
COLEMAN_POSICAO = -1
CUPS_ELEMENTS = [] # Lista para armazenar os elementos HTML dos copos
GAME_STATE = "menu" # "menu", "animating", "playing"
ANIMATION_INTERVAL_ID = None

# --- Elementos do DOM ---
main_menu = document.getElementById("main-menu")
game_screen = document.getElementById("game-screen")
play_button = document.getElementById("play-button")
status_message = document.getElementById("status-message")
cups_container = document.getElementById("cups-container")
pyscript_loading = document.getElementById("pyscript-loading")


# --- Funções Auxiliares ---
def set_status(message):
    status_message.innerText = message

def show_element(element):
    element.style.display = 'block'
def hide_element(element):
    element.style.display = 'none'

def disable_cups():
    for cup_wrapper in CUPS_ELEMENTS:
        cup_wrapper.classList.add('disabled')
        cup_wrapper.onclick = None # Remove o event listener

def enable_cups():
    for i, cup_wrapper in enumerate(CUPS_ELEMENTS):
        cup_wrapper.classList.remove('disabled')
        cup_wrapper.onclick = create_proxy(lambda event, idx=i: handle_cup_click(event, idx))


# --- Lógica do Jogo ---

def setup_game_screen():
    global CUPS_ELEMENTS
    cups_container.innerHTML = "" # Limpa qualquer copo anterior
    CUPS_ELEMENTS = []

    for i in range(NUM_COPOS):
        # Wrapper para o copo e Coleman
        cup_wrapper = document.createElement("button") # Usar button para acessibilidade e click
        cup_wrapper.id = f"cup-{i}"
        cup_wrapper.className = "cup-wrapper"
        cup_wrapper.onclick = create_proxy(lambda event, idx=i: handle_cup_click(event, idx))

        # Imagem do copo
        cup_img = document.createElement("img")
        cup_img.src = "copo.png"
        cup_img.className = "cup-image"
        cup_img.id = f"cup-img-{i}"

        # Imagem do Coleman (inicialmente escondida)
        coleman_img = document.createElement("img")
        coleman_img.src = "coleman.png"
        coleman_img.className = "coleman-visible coleman-hidden" # Escondido por padrão
        coleman_img.id = f"coleman-img-{i}"

        cup_wrapper.appendChild(cup_img)
        cup_wrapper.appendChild(coleman_img)
        cups_container.appendChild(cup_wrapper)
        CUPS_ELEMENTS.append(cup_wrapper)

def show_menu():
    global GAME_STATE
    GAME_STATE = "menu"
    hide_element(game_screen)
    show_element(main_menu)
    set_status("") # Limpar mensagem de status

def start_game():
    global GAME_STATE
    GAME_STATE = "animating"
    hide_element(main_menu)
    show_element(game_screen)
    setup_game_screen()
    reset_game()

def reset_game():
    global COLEMAN_POSICAO, GAME_STATE
    COLEMAN_POSICAO = random.randint(0, NUM_COPOS - 1)

    # Esconder todos os Colemans
    for i in range(NUM_COPOS):
        document.getElementById(f"coleman-img-{i}").classList.add("coleman-hidden")
        document.getElementById(f"cup-img-{i}").src = "copo.png" # Garante que todos são copos

    # Mostrar Coleman na posição inicial
    coleman_img_element = document.getElementById(f"coleman-img-{COLEMAN_POSICAO}")
    coleman_img_element.classList.remove("coleman-hidden")
    # Poderíamos mudar o src do copo para mostrar o coleman "dentro" do copo aberto
    # Mas para o efeito do jogo, vamos usar a imagem do copo fechado e a imagem do coleman sobre ela
    # document.getElementById(f"cup-img-{COLEMAN_POSICAO}").src = "copo_aberto_com_coleman.png" # Se tivéssemos essa imagem

    set_status("Light Weight! Onde está o Coleman?")
    disable_cups() # Desabilita cliques durante a animação

    setTimeout(create_proxy(hide_coleman_and_shuffle), 1500) # Mostra por 1.5s

def hide_coleman_and_shuffle():
    global GAME_STATE
    GAME_STATE = "animating"

    # Esconde o Coleman (volta a imagem do copo fechado e esconde o elemento do coleman)
    for i in range(NUM_COPOS):
        document.getElementById(f"coleman-img-{i}").classList.add("coleman-hidden")
        document.getElementById(f"cup-img-{i}").src = "copo.png" # Volta para o copo fechado

    set_status("Misturando... Preste atenção!")
    setTimeout(create_proxy(shuffle_cups), 500) # Pequeno atraso antes de misturar

def shuffle_cups():
    global COLEMAN_POSICAO, GAME_STATE, ANIMATION_INTERVAL_ID
    num_misturas = 15
    velocidade_mistura = 200 # ms entre cada "troca" lógica

    current_mix_count = 0

    # Para uma animação visual, seria mais complexo. Aqui, vamos apenas
    # trocar a posição lógica do Coleman para simular a mistura.
    def animate_mix_step():
        nonlocal current_mix_count
        if current_mix_count < num_misturas:
            idx1, idx2 = random.sample(range(NUM_COPOS), 2)
            
            # Atualiza a posição lógica do Coleman
            if COLEMAN_POSICAO == idx1:
                globals()['COLEMAN_POSICAO'] = idx2
            elif COLEMAN_POSICAO == idx2:
                globals()['COLEMAN_POSICAO'] = idx1
            
            current_mix_count += 1
        else:
            clearInterval(ANIMATION_INTERVAL_ID)
            set_status("Onde está o Coleman? Clique em um copo!")
            enable_cups() # Habilita cliques após a mistura
            GAME_STATE = "playing"

    ANIMATION_INTERVAL_ID = setInterval(create_proxy(animate_mix_step), velocidade_mistura)

def handle_cup_click(event, clicked_index):
    global GAME_STATE
    if GAME_STATE != "playing":
        return # Ignora cliques se não estiver no estado de jogo

    disable_cups() # Desabilita cliques para evitar múltiplas tentativas
    GAME_STATE = "animating"

    # Revela o conteúdo do copo clicado
    if clicked_index == COLEMAN_POSICAO:
        document.getElementById(f"coleman-img-{clicked_index}").classList.remove("coleman-hidden")
        set_status("YEAH BUDDY! Você encontrou o Coleman!")
    else:
        document.getElementById(f"coleman-img-{clicked_index}").classList.add("coleman-hidden") # Garante que o clicado é vazio
        document.getElementById(f"coleman-img-{COLEMAN_POSICAO}").classList.remove("coleman-hidden") # Revela onde estava
        set_status("Oops! Não era este. O Coleman estava aqui!")
    
    setTimeout(create_proxy(show_menu), 3000) # Volta ao menu principal após 3 segundos


# --- Inicialização ---
# Remove o carregamento do PyScript quando ele está pronto
def on_pyscript_ready():
    pyscript_loading.style.display = 'none' # Esconde a tela de carregamento
    show_menu() # Exibe o menu principal ao iniciar

# Adiciona o event listener para o botão de jogar
play_button.onclick = create_proxy(start_game)

# Chama a função de inicialização quando o PyScript estiver pronto
# (o PyScript já lida com o carregamento, então esta é uma forma de garantir que o DOM está pronto)
document.addEventListener("DOMContentLoaded", create_proxy(on_pyscript_ready))