import streamlit as st

from mercado_estudiantil import CATEGORIAS, Mercado

st.set_page_config(page_title="Mercado estudiantil", page_icon="📚", layout="wide")


def mostrar_anuncios(anuncios) -> None:
    if not anuncios:
        st.info("No hay anuncios que coincidan con la búsqueda.")
        return
    for a in anuncios:
        with st.container(border=True):
            titulo = a.titulo + ("  ·  VENDIDO" if a.estado != "disponible" else "")
            st.subheader(titulo)
            c1, c2, c3 = st.columns(3)
            c1.markdown(f"**Categoría:** {a.categoria}")
            c2.markdown(f"**Materia:** {a.materia}")
            c3.markdown(f"**Semestre:** {a.semestre}")
            st.markdown(f"**Precio:** ${a.precio:.2f}  |  **Vendedor:** {a.vendedor}")
            if a.descripcion:
                st.caption(a.descripcion)
            st.caption(f"Código del anuncio: {a.id}")


def pagina_publicar(mercado: Mercado) -> None:
    st.header("Publicar artículo")
    with st.form("form_publicar", clear_on_submit=True):
        categoria = st.selectbox("Categoría", CATEGORIAS)
        titulo = st.text_input("Título", placeholder="Ej. Cálculo de Stewart 8va ed.")
        materia = st.text_input("Materia", placeholder="Ej. Cálculo I")
        semestre = st.text_input("Semestre", placeholder="Ej. 2026-A")
        precio = st.number_input("Precio ($)", min_value=0.0, step=0.5, format="%.2f")
        vendedor = st.text_input("Tu nombre")
        contacto = st.text_input("Tu contacto (correo o WhatsApp)")
        descripcion = st.text_area("Descripción / estado (opcional)")
        enviado = st.form_submit_button("Publicar")

    if enviado:
        if not all([titulo.strip(), materia.strip(), semestre.strip(), vendedor.strip(), contacto.strip()]):
            st.error("Completa todos los campos obligatorios.")
            return
        try:
            anuncio = mercado.publicar(
                titulo=titulo.strip(),
                categoria=categoria,
                materia=materia.strip(),
                semestre=semestre.strip(),
                precio=precio,
                vendedor=vendedor.strip(),
                contacto=contacto.strip(),
                descripcion=descripcion.strip(),
            )
            st.success(f"¡Publicado! Guarda este código: **{anuncio.id}**")
        except ValueError as e:
            st.error(str(e))


def pagina_buscar(mercado: Mercado) -> None:
    st.header("Buscar por materia")
    c1, c2, c3 = st.columns(3)
    materia = c1.text_input("Materia", placeholder="Ej. cálculo")
    categoria = c2.selectbox("Categoría", ["Todas"] + CATEGORIAS)
    semestre = c3.text_input("Semestre", placeholder="Opcional")
    resultados = mercado.buscar(
        materia=materia,
        categoria="" if categoria == "Todas" else categoria,
        semestre=semestre,
    )
    st.write(f"{len(resultados)} resultado(s), ordenados por precio.")
    mostrar_anuncios(resultados)


def pagina_todos(mercado: Mercado) -> None:
    st.header("Todos los anuncios disponibles")
    mostrar_anuncios(mercado.buscar())


def pagina_contactar(mercado: Mercado) -> None:
    st.header("Contactar vendedor")
    codigo = st.text_input("Código del anuncio")
    if st.button("Ver contacto"):
        anuncio = mercado.obtener(codigo.strip())
        if not anuncio:
            st.error("No existe un anuncio con ese código.")
        else:
            st.success(f"Artículo: {anuncio.titulo} (${anuncio.precio:.2f})")
            st.markdown(f"**Vendedor:** {anuncio.vendedor}")
            st.markdown(f"**Contacto:** {anuncio.contacto}")


def pagina_gestionar(mercado: Mercado) -> None:
    st.header("Mis anuncios")
    st.write("Solo puedes modificar anuncios con el mismo contacto que usaste al publicar.")
    codigo = st.text_input("Código del anuncio")
    contacto = st.text_input("Tu contacto")
    c1, c2 = st.columns(2)
    if c1.button("Marcar como vendido"):
        if mercado.marcar_vendido(codigo.strip(), contacto.strip()):
            st.success("Anuncio marcado como vendido.")
        else:
            st.error("Código o contacto incorrecto.")
    if c2.button("Eliminar anuncio"):
        if mercado.eliminar(codigo.strip(), contacto.strip()):
            st.success("Anuncio eliminado.")
        else:
            st.error("Código o contacto incorrecto.")


def main() -> None:
    mercado = Mercado()
    st.sidebar.title("📚 Mercado estudiantil")
    paginas = {
        "Publicar artículo": pagina_publicar,
        "Buscar por materia": pagina_buscar,
        "Ver todos los anuncios": pagina_todos,
        "Contactar vendedor": pagina_contactar,
        "Gestionar mis anuncios": pagina_gestionar,
    }
    eleccion = st.sidebar.radio("Menú", list(paginas.keys()))
    paginas[eleccion](mercado)


main()