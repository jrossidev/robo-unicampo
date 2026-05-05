import os
import time
import requests
import threading
import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime
from dotenv import load_dotenv

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

load_dotenv()

# ==========================================
# 1. FUNÇÕES DO ROBÔ NO TOTALTRAC
# ==========================================

def iniciar_totaltrac(log_func):
    log_func("🤖 Abrindo o navegador Google Chrome...")
    login = os.getenv("TOTALTRAC_LOGIN")
    senha = os.getenv("TOTALTRAC_SENHA")

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=options)
    driver.get("https://totaltracmanager.com.br/login")
    wait = WebDriverWait(driver, 15)

    try:
        campo_usuario = wait.until(EC.presence_of_element_located((By.XPATH, "//input[not(@type='hidden') and not(@type='password')]")))
        campo_senha = driver.find_element(By.XPATH, "//input[@type='password']")
        
        campo_usuario.send_keys(login)
        time.sleep(0.5)
        campo_senha.send_keys(senha)
        time.sleep(0.5)
        campo_senha.send_keys(Keys.RETURN)
        
        log_func("⏳ Aguardando login no sistema...")
        wait.until(EC.url_contains("mapa"))
        time.sleep(3) 
        return driver
    except Exception as e:
        log_func(f"🔥 Erro no login do TotalTrac: {e}")
        driver.quit()
        return None


# --- FUNÇÃO DE ADICIONAR (ENTREGA) ---
def realizar_espelhamento(driver, placa, log_func):
    wait = WebDriverWait(driver, 15)
    actions = ActionChains(driver)
    
    try:
        log_func(f"   ➔ Navegando nos menus para INCLUIR a placa {placa}...")
        menu_logistica = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Logistica') or contains(text(), 'Logística')]")))
        driver.execute_script("arguments[0].click();", menu_logistica)
        time.sleep(1)
        
        submenu_espelhamento = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Espelhamento de Placa')]")))
        driver.execute_script("arguments[0].click();", submenu_espelhamento)
        time.sleep(3)
        
        btn_novo = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Novo Espelhamento')]")))
        driver.execute_script("arguments[0].click();", btn_novo)
        
        wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Criar Novo Espelhamento')]")))
        time.sleep(1)
        
        log_func("   ➔ Preenchendo Cliente (UNICAMPO)...")
        label_usuario = driver.find_element(By.XPATH, "//label[contains(text(), 'Usuário')]")
        actions.move_to_element(label_usuario).move_by_offset(0, 35).click().perform()
        time.sleep(1)
        actions.send_keys("UNICAMPO").perform()
        time.sleep(2)
        actions.send_keys(Keys.ENTER).perform()
        time.sleep(1)
        
        log_func(f"   ➔ Selecionando Placa ({placa})...")
        label_placa = driver.find_element(By.XPATH, "//label[contains(text(), 'Placas')]")
        actions.move_to_element(label_placa).move_by_offset(0, 35).click().perform()
        time.sleep(1.5)
        
        actions.send_keys(placa).perform()
        time.sleep(2) 
        
        try:
            select_all = driver.find_element(By.XPATH, "//*[contains(text(), 'Select All')]")
            driver.execute_script("arguments[0].click();", select_all)
        except:
            opcoes_placa = driver.find_elements(By.XPATH, f"//*[contains(text(), '{placa}')]")
            for op in opcoes_placa:
                if op.is_displayed():  
                    driver.execute_script("arguments[0].click();", op)
                    break
        time.sleep(1)
        
        titulo_modal = driver.find_element(By.XPATH, "//*[contains(text(), 'Criar Novo Espelhamento')]")
        actions.move_to_element(titulo_modal).click().perform()
        time.sleep(1)
        
        log_func("   ➔ Salvando inclusão...")
        btn_xpath = "//*[contains(text(), 'CONFIRMAR') or contains(text(), 'Confirmar') or contains(text(), 'confirmar')]"
        btn_confirmar = wait.until(EC.presence_of_element_located((By.XPATH, btn_xpath)))
        driver.execute_script("arguments[0].click();", btn_confirmar)
        
        time.sleep(4)
        log_func(f"   ✅ INCLUSÃO: Placa {placa} cadastrada com sucesso!\n")
        
    except Exception as e:
        log_func(f"   🔥 Erro ao cadastrar a placa {placa}: {e}\n")


# --- NOVA FUNÇÃO DE EXCLUIR (COLETA) ---
def deletar_espelhamento(driver, placa, log_func):
    wait = WebDriverWait(driver, 15)
    
    try:
        log_func(f"   ➔ Navegando nos menus para REMOVER a placa {placa}...")
        menu_logistica = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Logistica') or contains(text(), 'Logística')]")))
        driver.execute_script("arguments[0].click();", menu_logistica)
        time.sleep(1)
        
        submenu_espelhamento = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Espelhamento de Placa')]")))
        driver.execute_script("arguments[0].click();", submenu_espelhamento)
        
        log_func("   ➔ Pesquisando a placa na tabela...")
        
        # A MÁGICA AQUI: Usando o aria-label exato que você achou no inspecionar elemento!
        xpath_filtro = "//input[@aria-label='Placa Filter Input']"
        filtro_placa = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_filtro)))
        
        # Limpa o campo e digita a placa
        filtro_placa.clear()
        filtro_placa.send_keys(placa)
        time.sleep(2) # Espera a tabela filtrar e mostrar apenas a placa
        
        log_func("   ➔ Clicando na lixeira...")
        try:
            # Procura a lixeira na linha que tem o nome da placa (atualizado para tabelas ag-Grid)
            xpath_lixeira = f"//*[contains(text(), '{placa}')]/ancestor::*[@role='row']//button"
            lixeira = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, xpath_lixeira)))
            driver.execute_script("arguments[0].click();", lixeira)
        except:
            # Se não achar a placa depois de filtrar, é porque ela já foi deletada
            log_func(f"   ⚠️ Placa {placa} não encontrada na tabela. Ela já foi excluída do TotalTrac!\n")
            return

        time.sleep(1.5)
        
        log_func("   ➔ Confirmando a exclusão...")
        btn_confirmar = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Confirmar') or contains(text(), 'CONFIRMAR')]")))
        driver.execute_script("arguments[0].click();", btn_confirmar)

        time.sleep(3)
        log_func(f"   🗑️ EXCLUSÃO: Placa {placa} removida com sucesso do TotalTrac!\n")

    except Exception as e:
        log_func(f"   🔥 Erro inesperado ao tentar remover a placa {placa}: {e}\n")


# ==========================================
# 2. INTEGRAÇÃO VEX (A BIFURCAÇÃO MENTAL)
# ==========================================

def marcar_como_exportada(id_vistoria, api_key, uuid_empresa, log_func):
    url_exportar = f"https://gateway.vexsoft.com.br/api/v3/empresa/{uuid_empresa}/vistorias/{id_vistoria}/exportada"
    headers = {"X-API-Key": api_key, "Content-Type": "application/json"}
    try:
        requests.post(url_exportar, headers=headers)
    except Exception as e:
        log_func(f"   ⚠️ Erro de conexão ao tentar limpar a fila: {e}")

def executar_automacao(data_corte_str, log_func, btn_iniciar):
    api_key = os.getenv("VEX_API_KEY")
    uuid_empresa = os.getenv("VEX_UUID")
    url_fila = f"https://gateway.vexsoft.com.br/api/v3/empresa/{uuid_empresa}/vistorias/naoexportadas"
    headers = {"X-API-Key": api_key, "Content-Type": "application/json"}
    
    data_corte_obj = None
    if data_corte_str:
        try:
            data_corte_obj = datetime.strptime(data_corte_str, "%d/%m/%Y").date()
            log_func(f"📅 Filtro Ativo: Avaliando vistorias de {data_corte_str} em diante.")
        except ValueError:
            log_func("⚠️ ERRO: O formato da data está incorreto! Use DD/MM/AAAA.")
            btn_iniciar.config(state=tk.NORMAL, text="▶ INICIAR")
            return
    
    log_func("🌐 Iniciando varredura na fila do VEX...")
    driver_totaltrac = None

    try:
        while True:
            response_fila = requests.get(url_fila, headers=headers)
            
            if response_fila.status_code != 200:
                log_func(f"⚠️ Erro ao acessar a fila: {response_fila.status_code}")
                break
                
            fila_pendentes = response_fila.json().get("data", [])
            
            if not fila_pendentes:
                 log_func("\n✅ A fila acabou! Todas as vistorias foram processadas.")
                 break
                 
            log_func(f"\n🔍 Baixando lote de {len(fila_pendentes)} vistorias pendentes...")
            
            for item in fila_pendentes:
                id_vistoria = item.get("id")
                
                if id_vistoria:
                    url_detalhes = f"https://gateway.vexsoft.com.br/api/vistoria/v3/vistoria/{uuid_empresa}/{id_vistoria}"
                    response_detalhes = requests.get(url_detalhes, headers=headers)
                    
                    if response_detalhes.status_code == 200:
                        dados = response_detalhes.json()
                        vistoria_detalhe = dados[0] if isinstance(dados, list) and len(dados) > 0 else dados
                            
                        placa = vistoria_detalhe.get("placa")
                        tipo = int(vistoria_detalhe.get("tipo_vistoria", 0))
                        cliente = str(vistoria_detalhe.get("cliente", "")).upper()
                        
                        data_vistoria_raw = str(vistoria_detalhe.get("data", vistoria_detalhe.get("data_inclusao", "")))[:10]
                        data_vistoria_obj = None
                        
                        if data_vistoria_raw:
                            try:
                                if "-" in data_vistoria_raw:
                                    data_vistoria_obj = datetime.strptime(data_vistoria_raw, "%Y-%m-%d").date()
                                elif "/" in data_vistoria_raw:
                                    data_vistoria_obj = datetime.strptime(data_vistoria_raw, "%d/%m/%Y").date()
                            except:
                                pass
                        
                        if data_corte_obj and data_vistoria_obj:
                            if data_vistoria_obj < data_corte_obj:
                                marcar_como_exportada(id_vistoria, api_key, uuid_empresa, log_func)
                                continue 
                        
                        # ===============================================
                        # A BIFURCAÇÃO MENTAL: O ROBÔ TOMA A DECISÃO AQUI
                        # ===============================================
                        
                        if "UNICAMPO" in cliente:
                            
                            # SE FOR ENTREGA (1) -> ADICIONAR
                            if tipo == 1:
                                log_func(f"🎯 ENTREGA IDENTIFICADA: Placa {placa} (Preparando inclusão)")
                                if driver_totaltrac is None: driver_totaltrac = iniciar_totaltrac(log_func)
                                if driver_totaltrac: realizar_espelhamento(driver_totaltrac, placa, log_func)
                                    
                            # SE FOR COLETA (2) -> DELETAR
                            elif tipo == 2:
                                log_func(f"🛑 COLETA IDENTIFICADA: Placa {placa} (Preparando exclusão)")
                                if driver_totaltrac is None: driver_totaltrac = iniciar_totaltrac(log_func)
                                if driver_totaltrac: deletar_espelhamento(driver_totaltrac, placa, log_func)
                                    
                        else:
                            pass # IGNORA SE NÃO FOR UNICAMPO E DELETA DA FILA DO VEX
                            
                        marcar_como_exportada(id_vistoria, api_key, uuid_empresa, log_func)
                            
        if driver_totaltrac:
            log_func("\nFechando navegador... Trabalho concluído!")
            driver_totaltrac.quit()
        
        log_func("\n🎉 Processo finalizado com sucesso!")
            
    except Exception as e:
        log_func(f"🔥 Erro crítico: {e}")
        
    finally:
        btn_iniciar.config(state=tk.NORMAL, text="▶ INICIAR ROBÔ")

# ==========================================
# 3. INTERFACE GRÁFICA
# ==========================================

class AppJRS:
    def __init__(self, root):
        self.root = root
        self.root.title("JR Sistemas - Automação Logística")
        self.root.geometry("650x600")
        self.root.configure(bg="#0B1120") # Fundo azul bem escuro (Premium)
        self.root.resizable(False, False)

        # Cabeçalho
        lbl_titulo = tk.Label(root, text="🤖 Automação de logística", font=("Segoe UI", 20, "bold"), bg="#0B1120", fg="#3B82F6")
        lbl_titulo.pack(pady=(25, 2))
        
        lbl_sub = tk.Label(root, text="Sincronização automática", font=("Segoe UI", 10), bg="#0B1120", fg="#64748B")
        lbl_sub.pack(pady=(0, 20))

        # "Card" para o filtro de data
        frame_card = tk.Frame(root, bg="#1E293B", bd=0, highlightthickness=1, highlightbackground="#334155")
        frame_card.pack(pady=10, padx=45, fill="x")
        
        frame_inner = tk.Frame(frame_card, bg="#1E293B")
        frame_inner.pack(pady=20)
        
        lbl_data = tk.Label(frame_inner, text="Processar vistorias criadas A PARTIR de:", font=("Segoe UI", 11, "bold"), bg="#1E293B", fg="#E2E8F0")
        lbl_data.pack(pady=(0, 10))
        
        # Caixa de texto (Entry) "Gordinha" e estilizada
        self.entry_data = tk.Entry(frame_inner, font=("Segoe UI", 16, "bold"), width=12, justify="center", bg="#0F172A", fg="#38BDF8", borderwidth=0, insertbackground="#38BDF8", relief="flat")
        self.entry_data.pack(ipady=8) 
        
        data_hoje = datetime.now().strftime("%d/%m/%Y")
        self.entry_data.insert(0, data_hoje) 

        # Botão Principal
        self.btn_iniciar = tk.Button(root, text="▶ INICIAR", font=("Segoe UI", 12, "bold"), bg="#2563EB", fg="white", activebackground="#1D4ED8", activeforeground="white", width=25, borderwidth=0, relief="flat", cursor="hand2", command=self.iniciar_thread)
        self.btn_iniciar.pack(pady=20, ipady=5)

        # Terminal de Logs Suave
        self.txt_log = scrolledtext.ScrolledText(root, width=70, height=10, font=("Consolas", 10), bg="#020617", fg="#34D399", borderwidth=0, highlightthickness=1, highlightbackground="#1E293B", relief="flat", padx=10, pady=10)
        self.txt_log.pack(pady=(0, 20), padx=45, fill="both", expand=True)
        self.escrever_log("✔️ Sistema Pronto e Operacional.\n")

    def escrever_log(self, mensagem):
        self.txt_log.configure(state='normal')
        self.txt_log.insert(tk.END, mensagem + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.configure(state='disabled')

    def iniciar_thread(self):
        self.btn_iniciar.config(state=tk.DISABLED, text="⏳ PROCESSANDO...", bg="#475569")
        
        data_corte = self.entry_data.get().strip()
        self.escrever_log(f"\n{'='*50}")
        
        thread = threading.Thread(target=executar_automacao, args=(data_corte, self.escrever_log, self.btn_iniciar))
        thread.daemon = True
        thread.start()

if __name__ == "__main__":
    janela = tk.Tk()
    app = AppJRS(janela)
    janela.mainloop()