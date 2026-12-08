#!/usr/bin/env python3
"""
Mercado de segunda mano entre estudiantes.

Permite publicar artículos (libros, calculadoras, uniformes y apuntes),
buscarlos por materia y contactar al vendedor.

Usa solo la biblioteca estándar de Python y guarda los datos en un
archivo JSON, así que no necesita instalar nada.
"""

import json
import os
import unicodedata
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime

ARCHIVO_DATOS = "mercado.json"
CATEGORIAS = ["libro", "calculadora", "uniforme", "apuntes"]


def normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita tildes para facilitar la búsqueda."""
    texto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


@dataclass
class Anuncio:
    titulo: str
    categoria: str
    materia: str
    semestre: str
    precio: float
    vendedor: str
    contacto: str
    descripcion: str = ""
    estado: str = "disponible"  # "disponible" o "vendido"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    fecha: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

    def __str__(self) -> str:
        estado = "" if self.estado == "disponible" else " [VENDIDO]"
        lineas = [
            f"[{self.id}] {self.titulo}{estado}",
            f"    Categoría: {self.categoria} | Materia: {self.materia} | Semestre: {self.semestre}",
            f"    Precio: ${self.precio:.2f} | Vendedor: {self.vendedor}",
        ]
        if self.descripcion:
            lineas.append(f"    {self.descripcion}")
        return "\n".join(lineas)


class Mercado:
    """Gestiona los anuncios y su persistencia en disco."""

    def __init__(self, archivo: str = ARCHIVO_DATOS):
        self.archivo = archivo
        self.anuncios: list[Anuncio] = self._cargar()

    # ----- Persistencia -----
    def _cargar(self) -> list[Anuncio]:
        if not os.path.exists(self.archivo):
            return []
        with open(self.archivo, "r", encoding="utf-8") as f:
            return [Anuncio(**datos) for datos in json.load(f)]

    def _guardar(self) -> None:
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump([asdict(a) for a in self.anuncios], f, ensure_ascii=False, indent=2)

    # ----- Operaciones -----
    def publicar(self, **datos) -> Anuncio:
        if datos["categoria"] not in CATEGORIAS:
            raise ValueError(f"Categoría no válida. Opciones: {', '.join(CATEGORIAS)}")
        if datos["precio"] < 0:
            raise ValueError("El precio no puede ser negativo.")
        anuncio = Anuncio(**datos)
        self.anuncios.append(anuncio)
        self._guardar()
        return anuncio

    def buscar(self, materia: str = "", categoria: str = "", semestre: str = "") -> list[Anuncio]:
        """Busca anuncios disponibles. Todos los filtros son opcionales."""
        resultados = []
        for a in self.anuncios:
            if a.estado != "disponible":
                continue
            if materia and normalizar(materia) not in normalizar(a.materia):
                continue
            if categoria and normalizar(categoria) != normalizar(a.categoria):
                continue
            if semestre and normalizar(semestre) != normalizar(a.semestre):
                continue
            resultados.append(a)
        return sorted(resultados, key=lambda a: a.precio)

    def obtener(self, id_anuncio: str) -> Anuncio | None:
        return next((a for a in self.anuncios if a.id == id_anuncio), None)

    def marcar_vendido(self, id_anuncio: str, contacto: str) -> bool:
        return self._cambiar_estado(id_anuncio, contacto, "vendido")

    def eliminar(self, id_anuncio: str, contacto: str) -> bool:
        anuncio = self.obtener(id_anuncio)
        if not anuncio or anuncio.contacto != contacto:
            return False
        self.anuncios.remove(anuncio)
        self._guardar()
        return True

    def _cambiar_estado(self, id_anuncio: str, contacto: str, estado: str) -> bool:
        anuncio = self.obtener(id_anuncio)
        if not anuncio or anuncio.contacto != contacto:
            return False
        anuncio.estado = estado
        self._guardar()
        return True


# ----- Interfaz de consola -----
def pedir(texto: str, obligatorio: bool = True) -> str:
    while True:
        valor = input(texto).strip()
        if valor or not obligatorio:
            return valor
        print("  Este campo es obligatorio.")


def pedir_precio() -> float:
    while True:
        try:
            return float(input("Precio (ej. 150.50): ").replace(",", "."))
        except ValueError:
            print("  Ingresa un número válido.")


def mostrar_lista(anuncios: list[Anuncio]) -> None:
    if not anuncios:
        print("\nNo hay anuncios que coincidan.\n")
        return
    print()
    for a in anuncios:
        print(a)
        print()


def publicar(mercado: Mercado) -> None:
    print("\n--- Publicar artículo ---")
    print("Categorías:", ", ".join(CATEGORIAS))
    categoria = pedir("Categoría: ").lower()
    if categoria not in CATEGORIAS:
        print("  Categoría no válida.")
        return
    try:
        anuncio = mercado.publicar(
            titulo=pedir("Título (ej. 'Cálculo de Stewart 8va ed.'): "),
            categoria=categoria,
            materia=pedir("Materia (ej. Cálculo I): "),
            semestre=pedir("Semestre (ej. 2026-A): "),
            precio=pedir_precio(),
            vendedor=pedir("Tu nombre: "),
            contacto=pedir("Tu contacto (correo o WhatsApp): "),
            descripcion=pedir("Descripción / estado (opcional): ", obligatorio=False),
        )
    except ValueError as e:
        print(f"  Error: {e}")
        return
    print(f"\n¡Publicado! Código de tu anuncio: {anuncio.id}")
    print("Guarda este código para marcarlo como vendido o eliminarlo.\n")


def buscar(mercado: Mercado) -> None:
    print("\n--- Buscar ---")
    print("Deja en blanco los filtros que no quieras usar.")
    materia = pedir("Materia: ", obligatorio=False)
    categoria = pedir(f"Categoría ({'/'.join(CATEGORIAS)}): ", obligatorio=False)
    semestre = pedir("Semestre: ", obligatorio=False)
    mostrar_lista(mercado.buscar(materia, categoria, semestre))


def contactar(mercado: Mercado) -> None:
    print("\n--- Contactar vendedor ---")
    anuncio = mercado.obtener(pedir("Código del anuncio: "))
    if not anuncio:
        print("  No existe un anuncio con ese código.\n")
        return
    print(f"\nArtículo: {anuncio.titulo} (${anuncio.precio:.2f})")
    print(f"Vendedor: {anuncio.vendedor}")
    print(f"Contacto: {anuncio.contacto}")
    print("Sugerencia: escribe indicando el artículo y pregunta si sigue disponible.\n")


def gestionar(mercado: Mercado) -> None:
    print("\n--- Mis anuncios ---")
    id_anuncio = pedir("Código del anuncio: ")
    contacto = pedir("Tu contacto (el mismo que usaste al publicar): ")
    print("1) Marcar como vendido")
    print("2) Eliminar anuncio")
    opcion = pedir("Opción: ")
    if opcion == "1":
        ok = mercado.marcar_vendido(id_anuncio, contacto)
        print("  Marcado como vendido." if ok else "  No se pudo: código o contacto incorrecto.")
    elif opcion == "2":
        ok = mercado.eliminar(id_anuncio, contacto)
        print("  Anuncio eliminado." if ok else "  No se pudo: código o contacto incorrecto.")
    else:
        print("  Opción no válida.")
    print()


def main() -> None:
    mercado = Mercado()
    menu = {
        "1": ("Publicar artículo", lambda: publicar(mercado)),
        "2": ("Buscar por materia", lambda: buscar(mercado)),
        "3": ("Ver todos los anuncios", lambda: mostrar_lista(mercado.buscar())),
        "4": ("Contactar vendedor", lambda: contactar(mercado)),
        "5": ("Gestionar mis anuncios", lambda: gestionar(mercado)),
    }
    print("=== Mercado estudiantil de segunda mano ===")
    while True:
        print("\nMenú:")
        for clave, (nombre, _) in menu.items():
            print(f"  {clave}) {nombre}")
        print("  0) Salir")
        opcion = input("Elige una opción: ").strip()
        if opcion == "0":
            print("¡Hasta pronto!")
            break
        if opcion in menu:
            menu[opcion][1]()
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()