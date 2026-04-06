# Função para verificar e instalar pacotes automaticamente
verificar_instalar_pacotes <- function(pacotes) {
  pacotes_instalar <- c()
  
  for (p in pacotes) {
    if (!require(p, character.only = TRUE, quietly = TRUE)) {
      pacotes_instalar <- c(pacotes_instalar, p)
      cat(sprintf("⏳ Pacote '%s' não encontrado. Instalando...\n", p))
    }
  }
  
  if (length(pacotes_instalar) > 0) {
    install.packages(pacotes_instalar, dependencies = TRUE, quiet = FALSE)
    # Carregar os pacotes recém-instalados
    for (p in pacotes_instalar) {
      library(p, character.only = TRUE)
      cat(sprintf("✅ Pacote '%s' instalado e carregado com sucesso!\n", p))
    }
  } else {
    cat("✅ Todos os pacotes já estão instalados e foram carregados!\n")
  }
}

# Lista de pacotes necessários
pacotes_necessarios <- c("data.table", "rvest", "stringr", "httr", "utils")

# Verificar/instalar pacotes
verificar_instalar_pacotes(pacotes_necessarios)

# Função para baixar arquivo com verificação de existência
baixar_arquivo_inteligente <- function(url, destino = NULL, sobrescrever = FALSE) {
  # Extrair nome do arquivo da URL
  if (is.null(destino)) {
    nome_arquivo <- basename(url)
    destino <- file.path(getwd(), nome_arquivo)
  }
  
  # Verificar se arquivo já existe
  if (file.exists(destino) && !sobrescrever) {
    cat(sprintf("⚠️  Arquivo '%s' já existe. Use sobrescrever = TRUE para baixar novamente.\n", 
                basename(destino)))
    return(destino)
  }
  
  # Tentar baixar o arquivo
  cat(sprintf("📥 Baixando arquivo de: %s\n", url))
  tryCatch({
    # Usar download.file com modo adequado para cada SO
    if (.Platform$OS.type == "windows") {
      download.file(url, destfile = destino, mode = "wb", quiet = FALSE)
    } else {
      download.file(url, destfile = destino, method = "curl", quiet = FALSE)
    }
    
    if (file.exists(destino) && file.size(destino) > 0) {
      cat(sprintf("✅ Arquivo baixado com sucesso: %s (%.2f MB)\n", 
                  basename(destino), file.size(destino) / (1024^2)))
      return(destino)
    } else {
      stop("Arquivo baixado está vazio ou corrompido")
    }
  }, error = function(e) {
    cat(sprintf("❌ Erro ao baixar arquivo: %s\n", e$message))
    return(NULL)
  })
}

# URL base
url_base <- "https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar"

cat("🔍 Acessando página do INEP...\n")
pagina <- tryCatch({
  read_html(url_base)
}, error = function(e) {
  cat(sprintf("❌ Erro ao acessar página: %s\n", e$message))
  stop("Não foi possível acessar a página do INEP")
})

# Extrair links
links <- pagina %>%
  html_elements("a") %>%
  html_attr("href") %>%
  na.omit()  # Remover valores NA

cat(sprintf("📊 Total de links encontrados: %d\n", length(links)))

# Filtrar link do ano desejado (2022)
link_zip <- links[str_detect(links, "2022") & str_detect(links, "\\.zip$")]

if (length(link_zip) == 0) {
  # Tentar padrões alternativos
  link_zip <- links[str_detect(links, "2022") & str_detect(links, "(?i)zip")]
  
  if (length(link_zip) == 0) {
    cat("❌ Nenhum link para 2022 encontrado. Verificando anos disponíveis...\n")
    
    # Listar anos disponíveis
    anos_disponiveis <- unique(str_extract(links, "[0-9]{4}")) %>% na.omit()
    cat(sprintf("📅 Anos disponíveis: %s\n", paste(anos_disponiveis, collapse = ", ")))
    stop("Não foi possível encontrar o link para 2022")
  }
}

# Pegar o primeiro link encontrado
link_zip <- link_zip[1]

# Garantir URL completa
if (!str_detect(link_zip, "^http")) {
  if (str_detect(link_zip, "^/")) {
    # URL relativa começando com /
    link_zip <- paste0("https://www.gov.br", link_zip)
  } else {
    # URL relativa
    link_zip <- paste0(dirname(url_base), "/", link_zip)
  }
}

cat(sprintf("🔗 Link encontrado: %s\n", link_zip))

# Perguntar ao usuário se deseja baixar
cat("\n💡 Deseja baixar o arquivo agora?\n")
resposta <- readline("Digite 's' para sim ou 'n' para não: ")

if (tolower(resposta) == "s") {
  # Criar diretório para downloads se não existir
  dir_download <- file.path(getwd(), "downloads_inep")
  if (!dir.exists(dir_download)) {
    dir.create(dir_download)
    cat(sprintf("📁 Criando diretório: %s\n", dir_download))
  }
  
  # Definir caminho completo para download
  caminho_arquivo <- file.path(dir_download, "microdados_censo_escolar_2022.zip")
  
  # Baixar arquivo
  arquivo_baixado <- baixar_arquivo_inteligente(link_zip, caminho_arquivo, sobrescrever = FALSE)
  
  if (!is.null(arquivo_baixado)) {
    cat("\n✨ Download concluído com sucesso!\n")
    cat(sprintf("📂 Arquivo salvo em: %s\n", arquivo_baixado))
    
    # Perguntar se deseja extrair
    cat("\n💡 Deseja extrair o arquivo ZIP?\n")
    extrair_resposta <- readline("Digite 's' para sim ou 'n' para não: ")
    
    if (tolower(extrair_resposta) == "s") {
      dir_extracao <- file.path(dir_download, "extraido")
      if (!dir.exists(dir_extracao)) {
        dir.create(dir_extracao)
      }
      
      cat("📦 Extraindo arquivo...\n")
      unzip(arquivo_baixado, exdir = dir_extracao)
      cat(sprintf("✅ Arquivo extraído em: %s\n", dir_extracao))
      cat("📋 Conteúdo extraído:\n")
      print(list.files(dir_extracao, recursive = TRUE))
    }
  }
} else {
  cat("❌ Download cancelado pelo usuário.\n")
  cat(sprintf("📋 Link para download manual: %s\n", link_zip))
}

# Informações finais
cat("\n📌 Resumo:\n")
cat(sprintf("• URL base: %s\n", url_base))
cat(sprintf("• Link do arquivo: %s\n", link_zip))
cat(sprintf("• Pacotes carregados: %s\n", paste(pacotes_necessarios, collapse = ", ")))
