# código adaptado de datasus-02.py, para 27 estados e 5 anos (2000 - 2024).

import os
from pysus.online_data import SIH
import pandas as pd
import time
from datetime import datetime

# Forçar uso do protocolo FTP
os.environ['PYSUS_FTP'] = '1'

def baixar_dados_sih(uf, ano, meses=None, grupos='RD'):
    """
    Baixa dados do SIH tratando diferentes formatos de retorno
    
    Parâmetros:
    - uf: sigla do estado (ex: 'RJ')
    - ano: ano (ex: 2020)
    - meses: lista de meses [1,2,3] ou None para todos os meses
    - grupos: grupo do SIH (ex: 'RD')
    """
    
    # Se meses for None, baixar todos os meses (1 a 12)
    if meses is None:
        meses = list(range(1, 13))
        print(f"\n📥 Baixando {uf}/{ano} (todos os meses)...")
    else:
        print(f"\n📥 Baixando {uf}/{ano} (meses: {meses})...")
    
    try:
        # Se for uma lista com vários meses, baixar um por um
        if isinstance(meses, list) and len(meses) > 1:
            dfs = []
            meses_com_dados = []
            
            for mes in meses:
                try:
                    resultado = SIH.download(uf, ano, months=[mes], groups=grupos)
                    
                    if resultado is not None and hasattr(resultado, 'to_dataframe'):
                        df_mes = resultado.to_dataframe()
                        if len(df_mes) > 0:
                            dfs.append(df_mes)
                            meses_com_dados.append(mes)
                            print(f"   ✅ Mês {mes:02d}: {len(df_mes):,} registros")
                        else:
                            print(f"   ⚠️ Mês {mes:02d}: sem dados")
                    else:
                        print(f"   ❌ Mês {mes:02d}: falha no download")
                        
                except Exception as e:
                    print(f"   ❌ Mês {mes:02d}: erro - {str(e)[:50]}")
            
            if dfs:
                df_final = pd.concat(dfs, ignore_index=True)
                print(f"   📊 Total {uf}/{ano}: {len(df_final):,} registros em {len(meses_com_dados)} meses")
                return df_final
            else:
                print(f"   ❌ Nenhum dado encontrado para {uf}/{ano}")
                return None
        
        # Se for um único mês
        else:
            if not isinstance(meses, list):
                meses = [meses]
                
            resultado = SIH.download(uf, ano, months=meses, groups=grupos)
            
            if resultado is None:
                return None
            
            if hasattr(resultado, 'to_dataframe'):
                df = resultado.to_dataframe()
                print(f"   ✅ {len(df):,} registros")
                return df
            elif isinstance(resultado, list):
                dfs = []
                for i, item in enumerate(resultado):
                    if item is not None and hasattr(item, 'to_dataframe'):
                        df_item = item.to_dataframe()
                        if len(df_item) > 0:
                            dfs.append(df_item)
                if dfs:
                    df_final = pd.concat(dfs, ignore_index=True)
                    print(f"   ✅ {len(df_final):,} registros")
                    return df_final
            
            return None
            
    except Exception as e:
        print(f"   ❌ Erro: {str(e)[:100]}")
        return None


def baixar_todos_estados(anos, estados=None, grupos='RD', delay=1):
    """
    Baixa dados do SIH para todos os estados e anos especificados
    
    Parâmetros:
    - anos: lista de anos (ex: [2020, 2021, 2022])
    - estados: lista de UFs (None = todos os 27 estados)
    - grupos: grupo do SIH (ex: 'RD')
    - delay: segundos de espera entre downloads (evitar sobrecarga)
    
    Retorna:
    - DataFrame com todos os dados combinados
    """
    
    # Lista completa dos 27 estados brasileiros
    if estados is None:
        estados = [
            'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
            'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
            'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
        ]
    
    print("=" * 70)
    print("🚀 INICIANDO DOWNLOAD MÚLTIPLO - SIH/DATASUS")
    print("=" * 70)
    print(f"📅 Anos: {anos}")
    print(f"📍 Estados: {len(estados)} estados")
    print(f"📊 Total de combinações: {len(estados) * len(anos)}")
    print(f"⏱️  Estimativa: ~{len(estados) * len(anos) * 15} segundos")
    print("=" * 70)
    
    dados_agregados = []
    estatisticas = []
    
    inicio_total = datetime.now()
    
    for uf in estados:
        for ano in anos:
            print(f"\n{'─'*50}")
            print(f"🔄 Processando: {uf} - {ano}")
            print(f"{'─'*50}")
            
            inicio = datetime.now()
            
            # Baixar todos os meses do ano
            df = baixar_dados_sih(uf, ano, meses=None, grupos=grupos)
            
            fim = datetime.now()
            tempo = (fim - inicio).total_seconds()
            
            if df is not None and len(df) > 0:
                # Adicionar colunas de identificação
                df['UF'] = uf
                df['ANO'] = ano
                
                dados_agregados.append(df)
                
                estatisticas.append({
                    'uf': uf,
                    'ano': ano,
                    'registros': len(df),
                    'tempo_segundos': tempo,
                    'status': 'SUCESSO'
                })
                
                print(f"   ✅ SUCESSO! {len(df):,} registros em {tempo:.1f}s")
                
                # Salvar backup individual (opcional, comentar se não quiser)
                # backup_dir = 'backups'
                # os.makedirs(backup_dir, exist_ok=True)
                # df.to_parquet(f'{backup_dir}/SIH_{uf}_{ano}.parquet', index=False)
                
            else:
                estatisticas.append({
                    'uf': uf,
                    'ano': ano,
                    'registros': 0,
                    'tempo_segundos': tempo,
                    'status': 'FALHA'
                })
                print(f"   ❌ FALHA! Nenhum dado encontrado")
            
            # Pequeno delay para não sobrecarregar o servidor
            if delay > 0:
                time.sleep(delay)
    
    fim_total = datetime.now()
    tempo_total = (fim_total - inicio_total).total_seconds()
    
    print("\n" + "=" * 70)
    print("📊 RESUMO DO DOWNLOAD")
    print("=" * 70)
    
    # Estatísticas de sucesso
    df_estatisticas = pd.DataFrame(estatisticas)
    sucessos = df_estatisticas[df_estatisticas['status'] == 'SUCESSO']
    falhas = df_estatisticas[df_estatisticas['status'] == 'FALHA']
    
    print(f"✅ Total de sucessos: {len(sucessos)}/{len(estatisticas)}")
    print(f"❌ Total de falhas: {len(falhas)}/{len(estatisticas)}")
    print(f"📊 Total de registros: {sucessos['registros'].sum():,}")
    print(f"⏱️  Tempo total: {tempo_total/60:.1f} minutos")
    
    if len(falhas) > 0:
        print(f"\n⚠️  Falhas ocorreram para:")
        for _, row in falhas.iterrows():
            print(f"   - {row['uf']}/{row['ano']}")
    
    # Combinar todos os dados
    if dados_agregados:
        print("\n🔄 Combinando todos os DataFrames...")
        df_final = pd.concat(dados_agregados, ignore_index=True)
        print(f"✅ Total final: {len(df_final):,} registros")
        return df_final, df_estatisticas
    else:
        print("❌ Nenhum dado foi baixado com sucesso")
        return None, df_estatisticas


def salvar_resultados(df, estatisticas, prefixo='SIH_BRASIL'):
    """
    Salva os resultados em múltiplos formatos
    """
    if df is None:
        return
    
    print("\n" + "=" * 70)
    print("💾 SALVANDO RESULTADOS")
    print("=" * 70)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Salvar dados completos
    arquivo_csv = f"{prefixo}_{timestamp}.csv"
    print(f"📝 Salvando CSV: {arquivo_csv}")
    df.to_csv(arquivo_csv, index=False, encoding='utf-8')
    tamanho = os.path.getsize(arquivo_csv) / (1024 * 1024)
    print(f"   Tamanho: {tamanho:.2f} MB")
    
    # Salvar em Parquet (mais eficiente)
    arquivo_parquet = f"{prefixo}_{timestamp}.parquet"
    print(f"📦 Salvando Parquet: {arquivo_parquet}")
    df.to_parquet(arquivo_parquet, index=False)
    tamanho = os.path.getsize(arquivo_parquet) / (1024 * 1024)
    print(f"   Tamanho: {tamanho:.2f} MB")
    
    # Salvar estatísticas
    arquivo_stats = f"{prefixo}_estatisticas_{timestamp}.csv"
    print(f"📊 Salvando estatísticas: {arquivo_stats}")
    estatisticas.to_csv(arquivo_stats, index=False, encoding='utf-8')
    
    # Salvar metadados
    metadados = {
        'timestamp': timestamp,
        'total_registros': len(df),
        'total_ufs': df['UF'].nunique() if 'UF' in df.columns else 0,
        'anos': sorted(df['ANO'].unique()) if 'ANO' in df.columns else [],
        'colunas': len(df.columns),
        'memoria_mb': df.memory_usage(deep=True).sum() / (1024 * 1024)
    }
    
    print(f"\n📋 METADADOS:")
    for key, value in metadados.items():
        print(f"   {key}: {value}")


# ==================== EXECUÇÃO PRINCIPAL ====================

if __name__ == "__main__":
    
    print("\n" + "=" * 70)
    print("🏥 DOWNLOAD DE DADOS DO SIH - BRASIL")
    print("=" * 70)
    print("📌 Objetivo: 27 estados x 5 anos (2020-2024)")
    print("=" * 70)
    
    # Configuração
    ANOS = [2020, 2021, 2022, 2023, 2024]  # 5 anos
    # ANOS = [2020]  # Para teste rápido, descomente esta linha e comente a de cima
    
    print(f"\n📅 Período selecionado: {ANOS[0]} a {ANOS[-1]} ({len(ANOS)} anos)")
    print(f"📍 Total de estados: 27")
    print(f"📊 Total de combinações: {27 * len(ANOS)}")
    
    # Perguntar confirmação
    resposta = input("\n🎯 Confirmar início do download? (s/n): ")
    
    if resposta.lower() != 's':
        print("❌ Download cancelado pelo usuário")
        exit()
    
    # Iniciar download
    df_final, estatisticas = baixar_todos_estados(
        anos=ANOS,
        estados=None,  # None = todos os 27 estados
        grupos='RD',
        delay=1  # 1 segundo entre downloads
    )
    
    # Salvar resultados
    if df_final is not None:
        salvar_resultados(df_final, estatisticas, prefixo='SIH_BRASIL_27ESTADOS')
        
        # Mostrar amostra dos dados
        print("\n" + "=" * 70)
        print("📋 AMOSTRA DOS DADOS BAIXADOS")
        print("=" * 70)
        print("\nPrimeiras 10 linhas:")
        print(df_final.head(10))
        
        print("\nInformações por UF/ANO:")
        resumo = df_final.groupby(['UF', 'ANO']).size().reset_index(name='internacoes')
        print(resumo.head(20))
        
        print("\n" + "=" * 70)
        print("✅ PROCESSO CONCLUÍDO COM SUCESSO!")
        print("=" * 70)
        
    else:
        print("\n❌ Processo falhou - nenhum dado foi baixado")