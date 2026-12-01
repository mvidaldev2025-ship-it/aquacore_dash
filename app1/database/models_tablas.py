# database/models_tablas.py
from sqlalchemy import Table, MetaData
from database.db import engine

metadata = MetaData()

# Mapea la tabla existente sin recrearla
costos_semanales = Table(
    'costos_semanales',                   #Nombre de la tabla en la base de Datos
    metadata,                             #guarda automaticamente en un como catalogo
    autoload_with=engine                  #lee la estructura de columnas difectamente desde l base de datos existente  
)

estandares = Table(
    'estandares',
    metadata,
    autoload_with=engine)


estandares_curva = Table('estandares_curva', metadata, autoload_with=engine)
costo_ap_empresa = Table('costo_ap_empresa', metadata, autoload_with=engine, extend_existing=True)

precios_camaron = Table('precios_camaron', metadata, autoload_with=engine)

precio_balanceado = Table('precio_balanceado', metadata, autoload_with=engine)

parametros_proyecciones = Table('parametros_proyecciones', metadata, autoload_with=engine, extend_existing=True)

empresas_bot=Table(('empresas_bot'), metadata, autoload_with=engine)

factor_correccion_lb = Table('factor_correccion_lb', metadata, autoload_with=engine)

lotes_liquidados = Table('lotes_liquidados', metadata, autoload_with=engine)

compras_k_proveedores=Table('compras_k_proveedores',metadata,autoload_with=engine)

compras_k_reglas_categoria = Table('compras_k_reglas_categoria', metadata, autoload_with=engine)

compras_kardex = Table('compras_kardex', metadata, autoload_with=engine)

compras_k_reglas_sector = Table("compras_k_reglas_sector", metadata,autoload_with=engine)


compras_k_reglas_sector = Table('compras_k_reglas_sector', metadata, autoload_with=engine)

#precios_balanceado = Table(
 #   'precios_balanceado',
  #  metadata,
   # autoload_with=engine
#)

#precios_camaron = Table(
 #   'precios_camaron',
  #  metadata,
   # autoload_with=engine
#)

#factor_k = Table(
 #   'factor_k',
  #  metadata,
   # autoload_with=engine
#)

#estandares = Table(
 #   'estandares',
  #  metadata,
   # autoload_with=engine
#)

#raleos = Table(
 #   'raleos',
  #  metadata,
   # autoload_with=engine
#)