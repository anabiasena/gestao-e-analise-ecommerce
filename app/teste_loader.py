
from data_loader import carregar_dados, gerar_resumo

# Carregar os arquivos
dados = carregar_dados()

# Mostrar o resumo
resumo = gerar_resumo(dados)

print("\nRESUMO DOS ARQUIVOS DA OLIST")
print(resumo.to_string(index=False))

# Conferir as primeiras linhas dos produtos
print("\nPRIMEIROS PRODUTOS:")
print(dados["produtos"].head())
