import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from scipy import stats
import seaborn as sns
import matplotlib.pyplot as plt

# Configuración de página
st.set_page_config(page_title="Analizador de Excel Avanzado", layout="wide", initial_sidebar_state="expanded")

# CSS personalizado
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stAlert > div {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 Analizador de Datos Avanzado desde Excel")
st.markdown("Sube tu archivo Excel y obtén análisis completos con visualizaciones interactivas")

# Sidebar para configuraciones
st.sidebar.header("⚙️ Configuraciones")

uploaded_file = st.file_uploader("📥 Sube tu archivo Excel (.xlsx)", type=["xlsx"])

if uploaded_file:
    try:
        # Leer archivo Excel
        df = pd.read_excel(uploaded_file)
        st.success(f"✅ Archivo cargado: {uploaded_file.name}")
        
        # Información básica del dataset
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📋 Filas", df.shape[0])
        with col2:
            st.metric("📊 Columnas", df.shape[1])
        with col3:
            st.metric("💾 Tamaño", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
        with col4:
            st.metric("🔢 Valores nulos", df.isnull().sum().sum())

        # Limpieza automática mejorada
        st.subheader("🧹 Limpieza de Datos")
        
        # Opciones de limpieza en la sidebar
        st.sidebar.subheader("🧹 Opciones de Limpieza")
        remove_empty_cols = st.sidebar.checkbox("Eliminar columnas vacías", True)
        remove_duplicates = st.sidebar.checkbox("Eliminar filas duplicadas", True)
        null_threshold = st.sidebar.slider("Umbral para eliminar columnas con nulos (%)", 50, 100, 80)
        
        df_clean = df.copy()
        log = []

        if remove_empty_cols:
            cols_vacias = df_clean.columns[df_clean.isnull().all()].tolist()
            if cols_vacias:
                df_clean.drop(columns=cols_vacias, inplace=True)
                log.append(f"🗑️ Columnas vacías eliminadas: {len(cols_vacias)}")

        if remove_duplicates:
            duplicados = df_clean.duplicated().sum()
            if duplicados > 0:
                df_clean.drop_duplicates(inplace=True)
                log.append(f"🔄 Filas duplicadas eliminadas: {duplicados}")

        umbral = null_threshold / 100
        cols_nulas = [col for col in df_clean.columns if df_clean[col].isnull().mean() > umbral]
        if cols_nulas:
            df_clean.drop(columns=cols_nulas, inplace=True)
            log.append(f"❌ Columnas con >{null_threshold}% nulos eliminadas: {len(cols_nulas)}")

        # Mostrar log de limpieza
        if log:
            for entry in log:
                st.info(entry)
        else:
            st.success("✨ No se requiere limpieza adicional")

        # Pestañas para organizar el contenido
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Vista General", "📈 Análisis Estadístico", "📊 Visualizaciones", "🔍 Análisis Avanzado", "📝 Reporte"])

        with tab1:
            st.subheader("Vista General de los Datos")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("🔍 Muestra de datos")
                st.dataframe(df_clean.head(10), use_container_width=True)
                
            with col2:
                st.subheader("📊 Tipos de datos")
                dtype_info = pd.DataFrame({
                    'Tipo': df_clean.dtypes,
                    'No Nulos': df_clean.count(),
                    '% Nulos': (df_clean.isnull().sum() / len(df_clean) * 100).round(2)
                })
                st.dataframe(dtype_info, use_container_width=True)

            # Información de valores únicos
            st.subheader("🎯 Cardinalidad de columnas")
            unique_counts = df_clean.nunique().sort_values(ascending=False)
            fig_unique = px.bar(x=unique_counts.index, y=unique_counts.values,
                              title="Número de valores únicos por columna")
            fig_unique.update_xaxes(tickangle=45)
            st.plotly_chart(fig_unique, use_container_width=True)

        with tab2:
            st.subheader("📈 Análisis Estadístico Detallado")
            
            # Separar columnas por tipo
            numeric_cols = df_clean.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df_clean.select_dtypes(include=['object', 'category']).columns.tolist()
            datetime_cols = df_clean.select_dtypes(include=['datetime64']).columns.tolist()
            
            if numeric_cols:
                st.subheader("🔢 Columnas Numéricas")
                selected_numeric = st.multiselect("Selecciona columnas numéricas:", numeric_cols, default=numeric_cols[:3])
                
                if selected_numeric:
                    # Estadísticas descriptivas mejoradas
                    stats_df = df_clean[selected_numeric].describe()
                    
                    # Añadir estadísticas adicionales
                    additional_stats = pd.DataFrame(index=selected_numeric)
                    for col in selected_numeric:
                        additional_stats.loc[col, 'Varianza'] = df_clean[col].var()
                        additional_stats.loc[col, 'Asimetría'] = df_clean[col].skew()
                        additional_stats.loc[col, 'Curtosis'] = df_clean[col].kurtosis()
                        additional_stats.loc[col, 'Rango IQR'] = df_clean[col].quantile(0.75) - df_clean[col].quantile(0.25)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📊 Estadísticas Básicas")
                        st.dataframe(stats_df.round(3), use_container_width=True)
                    
                    with col2:
                        st.subheader("📊 Estadísticas Avanzadas")
                        st.dataframe(additional_stats.round(3), use_container_width=True)
                    
                    # Matriz de correlación
                    st.subheader("🔗 Matriz de Correlación")
                    if len(selected_numeric) > 1:
                        corr_matrix = df_clean[selected_numeric].corr()
                        fig_corr = px.imshow(corr_matrix, text_auto=True, aspect="auto",
                                           title="Matriz de Correlación",
                                           color_continuous_scale="RdBu_r")
                        st.plotly_chart(fig_corr, use_container_width=True)
                        
                        # Encontrar correlaciones más altas
                        high_corr = []
                        for i in range(len(corr_matrix.columns)):
                            for j in range(i+1, len(corr_matrix.columns)):
                                corr_val = corr_matrix.iloc[i, j]
                                if abs(corr_val) > 0.7:
                                    high_corr.append({
                                        'Variable 1': corr_matrix.columns[i],
                                        'Variable 2': corr_matrix.columns[j],
                                        'Correlación': corr_val
                                    })
                        
                        if high_corr:
                            st.subheader("⚠️ Correlaciones Altas (>0.7)")
                            st.dataframe(pd.DataFrame(high_corr), use_container_width=True)

            if categorical_cols:
                st.subheader("📝 Columnas Categóricas")
                selected_categorical = st.selectbox("Selecciona una columna categórica:", categorical_cols)
                
                if selected_categorical:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Frecuencias
                        freq_table = df_clean[selected_categorical].value_counts().head(10)
                        st.subheader(f"📊 Top 10 valores en {selected_categorical}")
                        st.dataframe(freq_table, use_container_width=True)
                    
                    with col2:
                        # Gráfico de barras
                        fig_cat = px.bar(x=freq_table.index, y=freq_table.values,
                                        title=f"Distribución de {selected_categorical}")
                        fig_cat.update_xaxes(tickangle=45)
                        st.plotly_chart(fig_cat, use_container_width=True)

        with tab3:
            st.subheader("📊 Visualizaciones Interactivas")
            
            if numeric_cols:
                # Configuración de gráficos
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    chart_type = st.selectbox("📈 Tipo de gráfico", 
                                            ["scatter", "line", "bar", "box", "violin", "histogram", "heatmap", "pair_plot"])
                
                with col2:
                    x_col = st.selectbox("📊 Eje X", numeric_cols + categorical_cols)
                
                with col3:
                    y_col = st.selectbox("📊 Eje Y", [None] + numeric_cols)
                
                # Color y tamaño opcionales
                color_col = st.selectbox("🎨 Color por:", [None] + categorical_cols + numeric_cols)
                size_col = st.selectbox("📏 Tamaño por:", [None] + numeric_cols)
                
                # Generar gráficos
                try:
                    if chart_type == "scatter" and y_col:
                        fig = px.scatter(df_clean, x=x_col, y=y_col, color=color_col, size=size_col,
                                       title=f"Gráfico de Dispersión: {x_col} vs {y_col}",
                                       hover_data=numeric_cols[:3])
                        
                    elif chart_type == "line" and y_col:
                        fig = px.line(df_clean, x=x_col, y=y_col, color=color_col,
                                     title=f"Gráfico de Líneas: {x_col} vs {y_col}")
                        
                    elif chart_type == "bar":
                        if y_col:
                            fig = px.bar(df_clean, x=x_col, y=y_col, color=color_col,
                                       title=f"Gráfico de Barras: {x_col} vs {y_col}")
                        else:
                            fig = px.histogram(df_clean, x=x_col, color=color_col,
                                             title=f"Distribución de {x_col}")
                    
                    elif chart_type == "box":
                        fig = px.box(df_clean, x=x_col, y=y_col, color=color_col,
                                   title=f"Diagrama de Cajas: {x_col} vs {y_col}")
                    
                    elif chart_type == "violin":
                        fig = px.violin(df_clean, x=x_col, y=y_col, color=color_col,
                                      title=f"Gráfico de Violín: {x_col} vs {y_col}")
                    
                    elif chart_type == "histogram":
                        fig = px.histogram(df_clean, x=x_col, color=color_col, nbins=30,
                                         title=f"Histograma de {x_col}")
                    
                    elif chart_type == "heatmap":
                        if len(numeric_cols) > 1:
                            corr_data = df_clean[numeric_cols].corr()
                            fig = px.imshow(corr_data, text_auto=True, aspect="auto",
                                          title="Mapa de Calor - Correlaciones")
                        else:
                            st.warning("Se necesitan al menos 2 columnas numéricas para el mapa de calor")
                            fig = None
                    
                    elif chart_type == "pair_plot":
                        if len(numeric_cols) >= 2:
                            selected_for_pair = st.multiselect("Selecciona columnas para pair plot:", 
                                                             numeric_cols, default=numeric_cols[:3])
                            if len(selected_for_pair) >= 2:
                                fig = px.scatter_matrix(df_clean[selected_for_pair], 
                                                      title="Matriz de Gráficos de Dispersión")
                            else:
                                fig = None
                        else:
                            st.warning("Se necesitan al menos 2 columnas numéricas")
                            fig = None
                    
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error al generar el gráfico: {str(e)}")

        with tab4:
            st.subheader("🔍 Análisis Avanzado")
            
            if numeric_cols:
                analysis_type = st.selectbox("Tipo de análisis:", 
                                           ["Detección de Outliers", "Pruebas de Normalidad", "Análisis de Tendencias"])
                
                if analysis_type == "Detección de Outliers":
                    selected_col = st.selectbox("Selecciona columna:", numeric_cols)
                    
                    # Método IQR
                    Q1 = df_clean[selected_col].quantile(0.25)
                    Q3 = df_clean[selected_col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outliers = df_clean[(df_clean[selected_col] < lower_bound) | 
                                       (df_clean[selected_col] > upper_bound)]
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("🎯 Outliers detectados", len(outliers))
                        st.metric("📊 Porcentaje", f"{len(outliers)/len(df_clean)*100:.2f}%")
                        
                        if len(outliers) > 0:
                            st.subheader("📋 Valores atípicos")
                            st.dataframe(outliers[selected_col].describe(), use_container_width=True)
                    
                    with col2:
                        # Box plot con outliers marcados
                        fig_outliers = px.box(df_clean, y=selected_col, 
                                            title=f"Detección de Outliers - {selected_col}")
                        st.plotly_chart(fig_outliers, use_container_width=True)
                
                elif analysis_type == "Pruebas de Normalidad":
                    selected_col = st.selectbox("Selecciona columna:", numeric_cols)
                    
                    # Prueba de normalidad
                    stat, p_value = stats.shapiro(df_clean[selected_col].dropna().sample(min(5000, len(df_clean))))
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📊 Prueba de Shapiro-Wilk")
                        st.metric("Estadístico", f"{stat:.4f}")
                        st.metric("P-valor", f"{p_value:.4f}")
                        
                        if p_value > 0.05:
                            st.success("✅ Los datos siguen una distribución normal")
                        else:
                            st.warning("⚠️ Los datos NO siguen una distribución normal")
                    
                    with col2:
                        # Q-Q plot
                        fig_qq = go.Figure()
                        
                        # Generar datos para Q-Q plot
                        sorted_data = np.sort(df_clean[selected_col].dropna())
                        n = len(sorted_data)
                        theoretical_quantiles = stats.norm.ppf(np.arange(1, n+1) / (n+1))
                        
                        fig_qq.add_trace(go.Scatter(x=theoretical_quantiles, y=sorted_data,
                                                  mode='markers', name='Datos observados'))
                        
                        # Línea de referencia
                        fig_qq.add_trace(go.Scatter(x=theoretical_quantiles, 
                                                  y=theoretical_quantiles * np.std(sorted_data) + np.mean(sorted_data),
                                                  mode='lines', name='Distribución normal teórica'))
                        
                        fig_qq.update_layout(title=f"Q-Q Plot - {selected_col}",
                                           xaxis_title="Cuantiles teóricos",
                                           yaxis_title="Cuantiles observados")
                        
                        st.plotly_chart(fig_qq, use_container_width=True)

        with tab5:
            st.subheader("📝 Reporte Ejecutivo")
            
            # Generar reporte automático
            st.markdown("### 📊 Resumen del Dataset")
            
            report_data = {
                "Métrica": ["Número de filas", "Número de columnas", "Columnas numéricas", 
                           "Columnas categóricas", "Valores faltantes", "Filas duplicadas"],
                "Valor": [df_clean.shape[0], df_clean.shape[1], len(numeric_cols), 
                         len(categorical_cols), df_clean.isnull().sum().sum(), 
                         df.duplicated().sum()]
            }
            
            st.table(pd.DataFrame(report_data))
            
            if numeric_cols:
                st.markdown("### 📈 Insights Principales")
                
                insights = []
                
                # Columna con mayor variabilidad
                if len(numeric_cols) > 0:
                    cv_data = {}
                    for col in numeric_cols:
                        mean_val = df_clean[col].mean()
                        std_val = df_clean[col].std()
                        if mean_val != 0:
                            cv_data[col] = std_val / abs(mean_val)
                    
                    if cv_data:
                        most_variable = max(cv_data, key=cv_data.get)
                        insights.append(f"• **{most_variable}** es la variable más variable (CV: {cv_data[most_variable]:.3f})")
                
                # Correlaciones fuertes
                if len(numeric_cols) > 1:
                    corr_matrix = df_clean[numeric_cols].corr()
                    strong_corrs = []
                    for i in range(len(corr_matrix.columns)):
                        for j in range(i+1, len(corr_matrix.columns)):
                            corr_val = abs(corr_matrix.iloc[i, j])
                            if corr_val > 0.7:
                                strong_corrs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
                    
                    if strong_corrs:
                        insights.append(f"• Se encontraron **{len(strong_corrs)}** correlaciones fuertes (>0.7)")
                
                # Valores faltantes
                missing_cols = df_clean.columns[df_clean.isnull().any()].tolist()
                if missing_cols:
                    insights.append(f"• **{len(missing_cols)}** columnas tienen valores faltantes")
                
                for insight in insights:
                    st.markdown(insight)
                
                # Recomendaciones
                st.markdown("### 💡 Recomendaciones")
                recommendations = []
                
                if df_clean.isnull().sum().sum() > 0:
                    recommendations.append("• Considerar estrategias de imputación para valores faltantes")
                
                if len([col for col in numeric_cols if df_clean[col].skew() > 2]) > 0:
                    recommendations.append("• Algunas variables tienen alta asimetría, considerar transformaciones")
                
                if len(strong_corrs) > 0:
                    recommendations.append("• Evaluar multicolinealidad antes de modelos predictivos")
                
                for rec in recommendations:
                    st.markdown(rec)

    except Exception as e:
        st.error(f"Error al procesar el archivo: {str(e)}")
        st.markdown("**Posibles soluciones:**")
        st.markdown("• Verificar que el archivo sea un Excel válido (.xlsx)")
        st.markdown("• Asegurar que el archivo no esté corrupto")
        st.markdown("• Verificar que tenga datos en la primera hoja")

else:
    st.info("👆 Sube un archivo Excel para comenzar el análisis")
    
    # Información de ejemplo
    st.markdown("### 🎯 Características del Analizador")
    
    features = [
        "📊 **Análisis estadístico completo**: Estadísticas descriptivas y avanzadas",
        "🧹 **Limpieza automática**: Eliminación de duplicados, valores nulos y columnas vacías",
        "📈 **Visualizaciones interactivas**: Más de 8 tipos de gráficos disponibles",
        "🔍 **Análisis avanzado**: Detección de outliers y pruebas de normalidad",
        "📝 **Reporte ejecutivo**: Resumen automático con insights y recomendaciones",
        "🎨 **Interfaz intuitiva**: Organizado en pestañas para mejor navegación"
    ]
    
    for feature in features:
        st.markdown(feature)