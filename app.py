import streamlit as st
import pandas as pd
import datetime

# CONFIGURACIÓN DE LA PÁGINA
st.set_page_config(
    page_title="Sistema Integral de Gestión (SIG)",
    page_icon="🍞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ESTILOS PERSONALIZADOS PREMIUM
st.markdown("""
    <style>
        /* Estilos generales */
        .main {
            background-color: #f8fafc;
        }
        .stButton>button {
            background-color: #0d9488 !important;
            color: white !important;
            border-radius: 8px !important;
            border: none !important;
            font-weight: 600 !important;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            background-color: #0f766e !important;
            transform: translateY(-2px);
        }
        /* Tarjetas informativas */
        .metric-card {
            background-color: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
            border-left: 5px solid #0d9488;
            margin-bottom: 20px;
        }
        .metric-value {
            font-size: 28px;
            font-weight: 700;
            color: #1e293b;
        }
        .metric-label {
            font-size: 14px;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
    </style>
""", unsafe_allow_html=True)

# ----------------- BASE DE DATOS EN MEMORIA (INICIALIZACIÓN) -----------------
if 'initialized' not in st.session_state:
    # 1. Insumos (Materias Primas)
    st.session_state.insumos = {
        "Harina 000 (kg)": {"stock": 150.0, "costo_unidad": 850.0, "minimo": 30.0},
        "Levadura Fresca (g)": {"stock": 5000.0, "costo_unidad": 1.5, "minimo": 1000.0},
        "Carne Picada (kg)": {"stock": 45.0, "costo_unidad": 4500.0, "minimo": 10.0},
        "Queso Muzzarella (kg)": {"stock": 25.0, "costo_unidad": 3800.0, "minimo": 5.0},
        "Bolsas de Despacho (un)": {"stock": 500.0, "costo_unidad": 50.0, "minimo": 100.0}
    }

    # 2. Recetas Base
    st.session_state.recetas = {
        "Pan de Hamburguesa (Lote x50 un)": {
            "ingredientes": {
                "Harina 000 (kg)": 3.0,
                "Levadura Fresca (g)": 150.0,
                "Bolsas de Despacho (un)": 1.0
            },
            "precio_venta": 8500.0  # Venta sugerida del lote entero a punto de venta
        },
        "Prepizza Especial (Lote x10 un)": {
            "ingredientes": {
                "Harina 000 (kg)": 2.5,
                "Levadura Fresca (g)": 100.0,
                "Queso Muzzarella (kg)": 1.5
            },
            "precio_venta": 12000.0
        }
    }

    # 3. Stock de Productos Terminados en Fábrica
    st.session_state.productos_terminados = {
        "Pan de Hamburguesa (Lote x50 un)": 5,
        "Prepizza Especial (Lote x10 un)": 8,
        "Gaseosa Cola 1.5L (un)": 48  # Ejemplo de producto de reventa directo sin receta
    }

    # 4. Puntos de Venta (Stock local en cada destino)
    st.session_state.puntos_venta = {
        "Buffet del Club": {
            "Pan de Hamburguesa (Lote x50 un)": 2,
            "Prepizza Especial (Lote x10 un)": 3,
            "Gaseosa Cola 1.5L (un)": 12
        },
        "Almacén Familiar": {
            "Pan de Hamburguesa (Lote x50 un)": 1,
            "Prepizza Especial (Lote x10 un)": 2,
            "Gaseosa Cola 1.5L (un)": 10
        },
        "Hamburguesería Externa": {
            "Pan de Hamburguesa (Lote x50 un)": 4,
            "Prepizza Especial (Lote x10 un)": 0,
            "Gaseosa Cola 1.5L (un)": 0
        }
    }

    # 5. Registro de Transacciones Financieras (Caja)
    st.session_state.caja = [
        {"fecha": "2026-05-25", "origen": "Buffet del Club", "tipo": "Ingreso", "descripcion": "Venta buffet turno noche", "monto": 45000.0},
        {"fecha": "2026-05-26", "origen": "Fábrica", "tipo": "Egreso", "descripcion": "Compra repuesto amasadora", "monto": 15000.0}
    ]

    # 6. Cupones de Descuento
    st.session_state.cupones = {
        "PROMO10": {"tipo": "Porcentaje", "valor": 10, "descripcion": "10% de descuento en el Buffet", "activo": True},
        "PROMOALMACEN": {"tipo": "Monto Fijo ($)", "valor": 1500, "descripcion": "$1500 de descuento compras familiares", "activo": True}
    }

    st.session_state.initialized = True

# ----------------- NAVEGACIÓN LATERAL -----------------
with st.sidebar:
    st.image("https://img.icons8.com/isometric/512/bakery.png", width=120)
    st.title("SIG - Panificados")
    st.markdown("Plataforma de Control Integrado")
    st.markdown("---")
    
    modulo = st.radio(
        "Seleccioná el Módulo:",
        [
            "📋 Central de Recetas",
            "🏭 Producción Diaria",
            "📦 Gestión de Stock",
            "🚚 Despachos e Inventarios",
            "💰 Caja Diaria y Balances",
            "🎟️ Cupones y Descuentos QR"
        ]
    )
    
    st.markdown("---")
    st.info("💡 Consejo: Podés usar la aplicación en el celular de manera responsive.")

# ----------------- DESARROLLO DE LOS MÓDULOS -----------------

# ================= MÓDULO 1: RECETAS Y COSTOS =================
if modulo == "📋 Central de Recetas":
    st.subheader("📋 Central de Recetas e Ingeniería de Costos")
    st.write("Acá gestionás tus recetas y calculás de manera automática los costos reales según el valor de tus insumos.")

    col_receta_1, col_receta_2 = st.columns([2, 1])

    with col_receta_1:
        st.write("### Fórmulas Actuales")
        for nombre_receta, datos in list(st.session_state.recetas.items()):
            with st.expander(f"🍞 {nombre_receta}"):
                st.write("**Ingredientes necesarios y proporciones:**")
                
                # Tabla para calcular costos dinámicamente
                detalles_ingredientes = []
                costo_total_receta = 0.0
                
                for ing, cant in datos["ingredientes"].items():
                    costo_u = st.session_state.insumos[ing]["costo_unidad"]
                    costo_parcial = cant * costo_u
                    costo_total_receta += costo_parcial
                    detalles_ingredientes.append({
                        "Ingrediente": ing,
                        "Cantidad Requerida": cant,
                        "Costo por Unidad ($)": f"${costo_u:,.2f}",
                        "Costo Total Proporción": f"${costo_parcial:,.2f}"
                    })
                
                df_ing = pd.DataFrame(detalles_ingredientes)
                st.table(df_ing)
                
                # Métricas de la Receta
                margen_absoluto = datos["precio_venta"] - costo_total_receta
                porcentaje_margen = (margen_absoluto / datos["precio_venta"]) * 100 if datos["precio_venta"] > 0 else 0
                
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Costo de Producción", f"${costo_total_receta:,.2f}")
                col_m2.metric("Precio de Despacho", f"${datos['precio_venta']:,.2f}")
                col_m3.metric("Margen Estimado", f"{porcentaje_margen:.1f}%", f"${margen_absoluto:,.2f}")

                # Botón para eliminar receta
                if st.button("Eliminar Receta", key=f"del_{nombre_receta}"):
                    del st.session_state.recetas[nombre_receta]
                    if nombre_receta in st.session_state.productos_terminados:
                        del st.session_state.productos_terminados[nombre_receta]
                    st.rerun()

    with col_receta_2:
        st.write("### ➕ Crear Nueva Receta / Producto")
        tipo_nuevo = st.selectbox("Seleccioná Tipo de Producto:", ["Elaborado (Con Receta)", "Directo / Reventa (Sin Receta)"])

        if tipo_nuevo == "Elaborado (Con Receta)":
            nombre_nueva_receta = st.text_input("Nombre de la Receta (ej: Facturas x Doce):")
            precio_v_nuevo = st.number_input("Precio de venta / despacho sugerido ($):", min_value=0.0, value=1000.0)
            
            st.write("**Seleccionar Ingredientes para la Receta:**")
            ingredientes_seleccionados = {}
            for ing_nombre in st.session_state.insumos.keys():
                activar = st.checkbox(f"Usar {ing_nombre}", key=f"check_{ing_nombre}")
                if activar:
                    cant_ing = st.number_input(f"Cantidad requerida de {ing_nombre}:", min_value=0.01, step=0.1, key=f"val_{ing_nombre}")
                    ingredientes_seleccionados[ing_nombre] = cant_ing

            if st.button("Guardar Receta"):
                if nombre_nueva_receta and ingredientes_seleccionados:
                    st.session_state.recetas[nombre_nueva_receta] = {
                        "ingredientes": ingredientes_seleccionados,
                        "precio_venta": precio_v_nuevo
                    }
                    # Crear contenedor de stock en terminado
                    st.session_state.productos_terminados[nombre_nueva_receta] = 0
                    st.success(f"Receta '{nombre_nueva_receta}' creada exitosamente.")
                    st.rerun()
                else:
                    st.error("Por favor completa el nombre de la receta y selecciona al menos un ingrediente.")
        
        else:
            # Producto de reventa directo sin receta
            nombre_prod_directo = st.text_input("Nombre del Producto de Reventa:")
            stock_inicial = st.number_input("Stock Inicial en Fábrica:", min_value=0, value=0)
            if st.button("Agregar Producto Directo"):
                if nombre_prod_directo:
                    st.session_state.productos_terminados[nombre_prod_directo] = stock_inicial
                    st.success(f"Producto '{nombre_prod_directo}' registrado en stock.")
                    st.rerun()

# ================= MÓDULO 2: PRODUCCIÓN DIARIA =================
elif modulo == "🏭 Producción Diaria":
    st.subheader("🏭 Registro de Lotes Producidos")
    st.write("Cuando se termina de elaborar un lote en la fábrica, cargalo acá para rebajar materias primas y aumentar productos listos.")

    col_prod_1, col_prod_2 = st.columns([1, 1])

    with col_prod_1:
        st.write("### Registrar Nueva Producción")
        receta_a_producir = st.selectbox("Selecciona la receta a elaborar:", list(st.session_state.recetas.keys()))
        cant_lotes = st.number_input("Cantidad de lotes elaborados hoy:", min_value=1, value=1, step=1)

        # Mostrar cálculo de insumos requeridos antes de confirmar
        receta_data = st.session_state.recetas[receta_a_producir]
        st.markdown("**Se van a consumir las siguientes cantidades de insumos de tu fábrica:**")
        
        viable = True
        for insumo_req, cant_req in receta_data["ingredientes"].items():
            total_necesario = cant_req * cant_lotes
            stock_actual = st.session_state.insumos[insumo_req]["stock"]
            
            if stock_actual >= total_necesario:
                st.write(f"✔️ **{insumo_req}:** Requiere {total_necesario:.2f} | En Stock: {stock_actual:.2f}")
            else:
                st.write(f"❌ **{insumo_req}:** Requiere {total_necesario:.2f} | En Stock: {stock_actual:.2f} *(Insuficiente)*")
                viable = False

        if st.button("Confirmar Elaboración de Lote"):
            if viable:
                # Restar insumos
                for insumo_req, cant_req in receta_data["ingredientes"].items():
                    st.session_state.insumos[insumo_req]["stock"] -= (cant_req * cant_lotes)
                
                # Sumar a producto terminado
                st.session_state.productos_terminados[receta_a_producir] += cant_lotes
                st.success(f"✅ ¡Producción Registrada! {cant_lotes} lotes de {receta_a_producir} agregados al depósito.")
                st.rerun()
            else:
                st.error("No es posible registrar la producción debido a que no tenés suficientes insumos en stock.")

    with col_prod_2:
        st.write("### Lotes en Stock Fábrica Actual")
        datos_fabricados = []
        for prod, stock in st.session_state.productos_terminados.items():
            if prod in st.session_state.recetas: # Filtrar elaborados
                datos_fabricados.append({"Producto": prod, "Lotes Listos en Depósito": stock})
        
        if datos_fabricados:
            st.table(pd.DataFrame(datos_fabricados))
        else:
            st.info("No hay productos elaborados en el catálogo.")

# ================= MÓDULO 3: GESTIÓN DE STOCK =================
elif modulo == "📦 Gestión de Stock":
    st.subheader("📦 Panel de Inventario de Fábrica")
    st.write("Monitoreá y editá tu inventario crítico de materias primas y productos listos.")

    tab_insumos, tab_terminados = st.tabs(["Insumos / Materias Primas", "Productos Terminados"])

    with tab_insumos:
        col_t1, col_t2 = st.columns([2, 1])
        
        with col_t1:
            st.write("### Stock en Fábrica")
            df_insumos_data = []
            for name, details in st.session_state.insumos.items():
                estado = "✔️ OK"
                if details["stock"] <= details["minimo"]:
                    estado = "🚨 BAJO STOCK"
                
                df_insumos_data.append({
                    "Insumo": name,
                    "Cantidad Actual": details["stock"],
                    "Mínimo Alerta": details["minimo"],
                    "Costo Unitario ($)": f"${details['costo_unidad']:,.2f}",
                    "Estado": estado
                })
            
            df_insumos = pd.DataFrame(df_insumos_data)
            st.dataframe(df_insumos, use_container_width=True)

        with col_t2:
            st.write("### ⚙️ Actualizar Valores e Insumos")
            with st.expander("Modificar Stock / Precios"):
                insumo_select = st.selectbox("Selecciona Insumo a editar:", list(st.session_state.insumos.keys()))
                nuevo_stock = st.number_input("Nuevo Nivel de Stock:", value=st.session_state.insumos[insumo_select]["stock"])
                nuevo_costo = st.number_input("Nuevo Costo Unitario ($):", value=st.session_state.insumos[insumo_select]["costo_unidad"])
                nuevo_minimo = st.number_input("Nuevo Mínimo Alerta:", value=st.session_state.insumos[insumo_select]["minimo"])
                
                if st.button("Guardar Cambios Insumo"):
                    st.session_state.insumos[insumo_select]["stock"] = nuevo_stock
                    st.session_state.insumos[insumo_select]["costo_unidad"] = nuevo_costo
                    st.session_state.insumos[insumo_select]["minimo"] = nuevo_minimo
                    st.success("Insumo actualizado.")
                    st.rerun()

            with st.expander("➕ Crear Nuevo Insumo"):
                nombre_ins_nuevo = st.text_input("Nombre del nuevo insumo (ej: Dulce de Leche kg):")
                stock_ins_nuevo = st.number_input("Stock Inicial:", min_value=0.0, value=10.0)
                costo_ins_nuevo = st.number_input("Costo Unitario Inicial ($):", min_value=0.0, value=100.0)
                min_ins_nuevo = st.number_input("Mínimo para alerta visual:", min_value=0.0, value=2.0)
                
                if st.button("Crear Insumo"):
                    if nombre_ins_nuevo:
                        st.session_state.insumos[nombre_ins_nuevo] = {
                            "stock": stock_ins_nuevo,
                            "costo_unidad": costo_ins_nuevo,
                            "minimo": min_ins_nuevo
                        }
                        st.success(f"Insumo '{nombre_ins_nuevo}' incorporado.")
                        st.rerun()

    with tab_terminados:
        col_p1, col_p2 = st.columns([2, 1])
        
        with col_p1:
            st.write("### Productos Listos en Fábrica")
            df_prod_data = []
            for name, qty in st.session_state.productos_terminados.items():
                df_prod_data.append({
                    "Producto / Detalle": name,
                    "Cantidad Disponible": qty,
                })
            
            df_prod = pd.DataFrame(df_prod_data)
            st.dataframe(df_prod, use_container_width=True)

        with col_p2:
            st.write("### Ajuste Manual de Producto Terminado")
            ajust_prod = st.selectbox("Selecciona Producto:", list(st.session_state.productos_terminados.keys()))
            cant_ajust = st.number_input("Nuevo Stock Manual:", value=st.session_state.productos_terminados[ajust_prod])
            if st.button("Ajustar Stock Producto"):
                st.session_state.productos_terminados[ajust_prod] = cant_ajust
                st.success("Stock de producto terminado modificado manualmente.")
                st.rerun()

# ================= MÓDULO 4: DESPACHOS E INVENTARIOS =================
elif modulo == "🚚 Despachos e Inventarios":
    st.subheader("🚚 Distribución y Logística de Puntos de Venta")
    st.write("Controlá la salida de productos terminados desde la fábrica central hacia los diferentes destinos comerciales.")

    col_d1, col_d2 = st.columns([1, 1])

    with col_d1:
        st.write("### Registrar Nuevo Despacho")
        origen_p = st.selectbox("Desde Fábrica Central:", ["Fábrica"])
        producto_despachar = st.selectbox("Producto a despachar:", list(st.session_state.productos_terminados.keys()))
        destino_p = st.selectbox("Punto de Venta Destino:", list(st.session_state.puntos_venta.keys()))
        
        stock_disp_fabrica = st.session_state.productos_terminados[producto_despachar]
        st.info(f"Stock disponible en Fábrica: **{stock_disp_fabrica} unidades**")
        
        cant_despachar = st.number_input("Cantidad a enviar:", min_value=1, max_value=max(1, stock_disp_fabrica), value=1)

        if st.button("Confirmar Envío"):
            if stock_disp_fabrica >= cant_despachar:
                # Descontar de Fábrica
                st.session_state.productos_terminados[producto_despachar] -= cant_despachar
                
                # Asegurar que el producto existe en el destino
                if producto_despachar not in st.session_state.puntos_venta[destino_p]:
                    st.session_state.puntos_venta[destino_p][producto_despachar] = 0
                
                # Sumar al Destino
                st.session_state.puntos_venta[destino_p][producto_despachar] += cant_despachar
                
                st.success(f"🚚 ¡Despacho Exitoso! Se movieron {cant_despachar} de {producto_despachar} a {destino_p}.")
                st.rerun()
            else:
                st.error("No hay suficiente stock en fábrica para despachar esa cantidad.")

    with col_d2:
        st.write("### Stock Actual en Puntos de Venta")
        selec_destino_vista = st.selectbox("Seleccionar Destino para consultar stock:", list(st.session_state.puntos_venta.keys()))
        
        stock_destino_items = []
        for p, q in st.session_state.puntos_venta[selec_destino_vista].items():
            stock_destino_items.append({"Producto": p, "Cantidad en Sucursal": q})
        
        if stock_destino_items:
            st.table(pd.DataFrame(stock_destino_items))
        else:
            st.info("Este punto de venta aún no cuenta con stock registrado.")

# ================= MÓDULO 5: CAJA DIARIA Y BALANCES =================
elif modulo == "💰 Caja Diaria y Balances":
    st.subheader("💰 Módulo Financiero Integrado")
    st.write("Visualizá balances separados para comprender de dónde proviene tu rentabilidad real.")

    # 1. Indicadores Financieros
    total_ingresos = sum(item["monto"] for item in st.session_state.caja if item["tipo"] == "Ingreso")
    total_egresos = sum(item["monto"] for item in st.session_state.caja if item["tipo"] == "Egreso")
    balance_neto = total_ingresos - total_egresos

    col_fin1, col_fin2, col_fin3 = st.columns(3)
    
    with col_fin1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Ingresos Totales</div>
                <div class="metric-value" style="color: #0d9488;">+ ${total_ingresos:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    with col_fin2:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #ef4444;">
                <div class="metric-label">Egresos / Costos</div>
                <div class="metric-value" style="color: #ef4444;">- ${total_egresos:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    with col_fin3:
        color_balance = "#0d9488" if balance_neto >= 0 else "#ef4444"
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: {color_balance};">
                <div class="metric-label">Caja Neta Global</div>
                <div class="metric-value" style="color: {color_balance};">${balance_neto:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    # 2. Operaciones de Caja
    col_caja_1, col_caja_2 = st.columns([1, 1])

    with col_caja_1:
        st.write("### Registrar Movimiento de Caja")
        tipo_mov = st.selectbox("Tipo de Movimiento:", ["Ingreso", "Egreso"])
        sucursal_mov = st.selectbox("Origen / Destino del Dinero:", ["Fábrica Central", "Buffet del Club", "Almacén Familiar"])
        monto_mov = st.number_input("Monto ($):", min_value=1.0, step=100.0)
        desc_mov = st.text_input("Concepto / Descripción del movimiento:")
        fecha_mov = st.date_input("Fecha:", datetime.date.today())

        if st.button("Registrar Transacción"):
            if desc_mov:
                st.session_state.caja.append({
                    "fecha": str(fecha_mov),
                    "origen": sucursal_mov,
                    "tipo": tipo_mov,
                    "descripcion": desc_mov,
                    "monto": monto_mov
                })
                st.success("Operación guardada exitosamente.")
                st.rerun()
            else:
                st.error("Por favor, ingresa una descripción para el registro.")

    with col_caja_2:
        st.write("### Historial de Movimientos")
        df_caja = pd.DataFrame(st.session_state.caja)
        if not df_caja.empty:
            df_caja = df_caja[["fecha", "origen", "tipo", "descripcion", "monto"]]
            st.dataframe(df_caja, use_container_width=True)
            
            if st.button("Limpiar Registro de Caja"):
                st.session_state.caja = []
                st.rerun()
        else:
            st.info("No se han registrado movimientos de caja en esta jornada.")

# ================= MÓDULO 6: CUPONES Y DESCUENTOS QR =================
elif modulo == "🎟️ Cupones y Descuentos QR":
    st.subheader("🎟️ Módulo de Promociones y Códigos QR")
    st.write("Generá cupones dinámicos de descuento directamente en la pantalla. Generá un código QR escaneable por tu personal en el Buffet.")

    col_qr1, col_qr2 = st.columns([1, 1])

    with col_qr1:
        st.write("### Crear Código de Promoción")
        codigo_nuevo = st.text_input("Código de Cupón (ej: DESCUENTO20, PAN2026):").upper().replace(" ", "")
        tipo_cupon = st.selectbox("Tipo de Beneficio:", ["Porcentaje (%)", "Monto Fijo ($)"])
        valor_beneficio = st.number_input("Valor del Descuento:", min_value=1.0, value=15.0)
        desc_cupon = st.text_input("Detalles Cortos (ej: Descuento de 15% en Prepizzas):")

        if st.button("Generar Cupón"):
            if codigo_nuevo and desc_cupon:
                tipo_fmt = "Porcentaje" if tipo_cupon == "Porcentaje (%)" else "Monto Fijo ($)"
                st.session_state.cupones[codigo_nuevo] = {
                    "tipo": tipo_fmt,
                    "valor": valor_beneficio,
                    "descripcion": desc_cupon,
                    "activo": True
                }
                st.success(f"🎟️ ¡Cupón '{codigo_nuevo}' generado y listo para usar!")
                st.rerun()
            else:
                st.error("Por favor, completa todos los campos del formulario.")

    with col_qr2:
        st.write("### Cupones Vigentes y Generador QR")
        if st.session_state.cupones:
            cupon_seleccionado = st.selectbox("Selecciona un cupón para ver o escanear:", list(st.session_state.cupones.keys()))
            data_cup = st.session_state.cupones[cupon_seleccionado]
            
            st.info(f"**Detalles del Beneficio:** {data_cup['descripcion']}\n\n**Descuento aplicado:** {data_cup['valor']} ({data_cup['tipo']})")
            
            # GENERACIÓN DE CÓDIGO QR EN TIEMPO REAL (Usa API pública gratuita y segura)
            qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=180x180&data={cupon_seleccionado}"
            
            col_img, col_btn = st.columns([1, 1])
            with col_img:
                st.image(qr_api_url, caption=f"Código QR para: {cupon_seleccionado}")
            with col_btn:
                st.write("**Instrucciones de uso:**")
                st.write("1. Mostrá este código en tu Buffet o Almacén.")
                st.write("2. Al escanear con la cámara del celular, se valida instantáneamente.")
                
                if st.button("Eliminar / Desactivar Cupón"):
                    del st.session_state.cupones[cupon_seleccionado]
                    st.rerun()
        else:
            st.info("No hay promociones activas registradas en el panel.")
