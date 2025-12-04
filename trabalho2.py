import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# --- CONFIGURAÇÃO E FUNÇÕES DO BANCO DE DADOS ---
DB_NAME = 'historico_imc_gui.db'

def criar_tabela():
    """Conecta ao BD e cria a tabela 'pacientes' se ela não existir."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pacientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                endereco TEXT,
                peso REAL NOT NULL,
                altura REAL NOT NULL,
                imc REAL NOT NULL,
                classificacao TEXT NOT NULL,
                data_registro TEXT NOT NULL
            )
        ''')
        conn.commit()
    except sqlite3.Error as e:
        # Se houver um erro, exibe uma mensagem na interface
        messagebox.showerror("Erro no BD", f"Erro ao criar tabela: {e}")
    finally:
        if conn:
            conn.close()

def salvar_registro(nome, endereco, peso, altura, imc, classificacao):
    """Insere um novo registro de IMC na tabela."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        data_registro = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO pacientes (nome, endereco, peso, altura, imc, classificacao, data_registro)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (nome, endereco, peso, altura, imc, classificacao, data_registro))
        
        conn.commit()
        # Não exibe mensagem de sucesso para não atrapalhar o fluxo principal
        
    except sqlite3.Error as e:
        messagebox.showerror("Erro no BD", f"Erro ao salvar registro: {e}")
    finally:
        if conn:
            conn.close()

# --- FUNÇÕES DE LÓGICA E INTERFACE ---

def classificar_imc(imc):
    """Classifica o IMC de acordo com as faixas."""
    if imc < 17:
        return "Muito abaixo do peso"
    elif imc < 18.5:
        return "Abaixo do peso"
    elif imc < 25:
        return "Peso normal"
    elif imc < 30:
        return "Acima do peso"
    elif imc < 35:
        return "Obesidade I"
    elif imc < 40:
        return "Obesidade II (severa)"
    else:
        return "Obesidade III (mórbida)"

def calcular():
    """
    Calcula o IMC, atualiza a interface
    E SALVA O REGISTRO NO BANCO DE DADOS.
    """
    try:
        # 1. Obter dados e validar
        nome_val = nome.get().strip()
        endereco_val = ender.get().strip()
        altura_cm = float(altura.get())
        peso_kg = float(peso.get())
        
        if not nome_val or altura_cm <= 0 or peso_kg <= 0:
            resultado["text"] = "Erro: Preencha o nome e/ou use valores positivos."
            return

        # 2. Cálculo do IMC
        a_metros = altura_cm / 100
        imc = peso_kg / (a_metros ** 2)
        classificacao = classificar_imc(imc)
        
        # 3. Atualizar a interface
        texto = f"IMC: {imc:.2f}\n"
        texto += f"Classificação: {classificacao}"
        resultado["text"] = texto
        
        # 4. SALVAR NO BANCO DE DADOS
        salvar_registro(nome_val, endereco_val, peso_kg, a_metros, imc, classificacao)

    except ValueError:
        resultado["text"] = "Erro: Valores de Peso/Altura devem ser números."
    except Exception as e:
        resultado["text"] = f"Erro inesperado: {e}"

def limpar():
    """Limpa todos os campos da interface."""
    nome.delete(0, tk.END)
    ender.delete(0, tk.END)
    altura.delete(0, tk.END)
    peso.delete(0, tk.END)
    resultado["text"] = "RESULTADO" # Volta ao texto original

def sair():
    """Fecha a janela da aplicação."""
    tela.destroy()

def visualizar_historico():
    """Abre uma nova janela para mostrar todos os registros salvos."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('SELECT nome, imc, classificacao, data_registro FROM pacientes ORDER BY data_registro DESC')
        registros = cursor.fetchall()
        
        historico_window = tk.Toplevel(tela)
        historico_window.title("Histórico de IMC")
        historico_window.geometry("600x400")
        
        tk.Label(historico_window, text="📜 Histórico Completo de Cálculos", font=("Arial", 12, "bold")).pack(pady=10)
        
        if not registros:
            tk.Label(historico_window, text="Nenhum registro encontrado.").pack(pady=20)
            return

        # Cria uma área de texto para exibir os resultados
        historico_text = tk.Text(historico_window, width=70, height=15, wrap="word")
        historico_text.pack(padx=10, pady=10)
        
        for reg in registros:
            nome_p, imc_p, class_p, data_p = reg
            historico_text.insert(tk.END, f"Nome: {nome_p} | IMC: {imc_p:.2f} | Classificação: {class_p} | Data: {data_p}\n{'-'*60}\n")
        
        historico_text.config(state=tk.DISABLED) # Impede a edição
        
    except sqlite3.Error as e:
        messagebox.showerror("Erro no BD", f"Erro ao consultar histórico: {e}")
    finally:
        if conn:
            conn.close()

# --- INTERFACE TKINTER (GUI) ---

# 1. Inicializa o banco de dados
criar_tabela()

tela = tk.Tk()
tela.title("IMC")
tela.geometry("700x450") # Aumentei um pouco a altura para o novo botão

frame = tk.Frame(tela)
frame.pack(fill="both", expand=True, padx=10, pady=10)

# Título
titulo = tk.Label(frame, text="CÁLCULO DO IMC - ÍNDICE DE MASSA CORPORAL", font=("Arial", 14, "bold"))
titulo.place(x=10, y=10)

# Entradas de Dados
tk.Label(frame, text="NOME DO PACIENTE:").place(x=10, y=50)
nome = tk.Entry(frame, width=35)
nome.place(x=150, y=50)

tk.Label(frame, text="ENDEREÇO COMPLETO:").place(x=10, y=90)
ender = tk.Entry(frame, width=35)
ender.place(x=150, y=90)

tk.Label(frame, text="ALTURA (CM)").place(x=10, y=130)
altura = tk.Entry(frame, width=35)
altura.place(x=150, y=130)

tk.Label(frame, text="PESO (KG)").place(x=10, y=170)
peso = tk.Entry(frame, width=35)
peso.place(x=150, y=170)

# Área de Resultado
resultado = tk.Label(frame, text="RESULTADO", bd=1, relief="solid", width=30, height=10, justify=tk.LEFT, anchor='w', font=("Arial", 10))
resultado.place(x=440, y=130)

# Botões
tk.Button(frame, text="Calcular", width=15, command=calcular, bg="#4CAF50", fg="white").place(x=10, y=380)
tk.Button(frame, text="Reiniciar", width=15, command=limpar, bg="#FFC107").place(x=160, y=380)
tk.Button(frame, text="Histórico", width=15, command=visualizar_historico, bg="#2196F3", fg="white").place(x=310, y=380) # Novo Botão
tk.Button(frame, text="Sair", width=15, command=sair, bg="#F44336", fg="white").place(x=460, y=380)

tela.mainloop()