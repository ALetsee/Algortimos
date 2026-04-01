import json
import os

BANNER = r"""
 __       __              __                                                                  
/  \     /  |            /  |                                                                 
$$  \   /$$ |  ______   _$$ |_     ______    ______    ______    ______         __  __     __ 
$$$  \ /$$$ | /      \ / $$   |   /      \  /      \  /      \  /      \       /  |/  \   /  |
$$$$  /$$$$ |/$$$$$$  |$$$$$$/   /$$$$$$  |/$$$$$$  |/$$$$$$  |/$$$$$$  |      $$/ $$  \ /$$/ 
$$ $$ $$/$$ |$$    $$ |  $$ | __ $$ |  $$/ $$ |  $$ |$$ |  $$ |$$ |  $$ |       __  $$  /$$/  
$$ |$$$/ $$ |$$$$$$$$/   $$ |/  |$$ |      $$ \__$$ |$$ \__$$ |$$ \__$$ |      /  |  $$ $$/   
$$ | $/  $$ |$$       |  $$  $$/ $$ |      $$    $$/ $$    $$/ $$    $$/       $$/    $$$/    
$$/      $$/  $$$$$$$/    $$$$/  $$/        $$$$$$/   $$$$$$/   $$$$$$/                $/     
> """

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH  = os.path.join(SCRIPT_DIR, "metro_cdmx.json")

def cargar_grafo():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)
    grafo = {}
    for est, conexiones in data["grafo"].items():
        grafo[est] = {vec: linea for vec, linea in conexiones}
    return grafo

def mostrar_adyacencia(grafo):
    print("\n Lista de adyacencia")
    for est, vecinos in grafo.items():
        conexiones = ", ".join(f"{v}({l})" for v, l in vecinos.items())
        print(f"  {est:35s} -> {conexiones}")
    print(f"\n Total estaciones: {len(grafo)}\n")

def bfs(grafo, inicio, fin):
    if inicio not in grafo:
        return None, []
    if inicio == fin:
        return [inicio], []
    visitados    = {inicio}
    cola         = [[inicio, [inicio]]]
    orden_visita = [inicio]
    while cola:
        nodo, camino = cola.pop(0)
        for vecino in grafo[nodo]:
            if vecino not in visitados:
                visitados.add(vecino)
                nuevo_camino = camino + [vecino]
                orden_visita.append(vecino)
                if vecino == fin:
                    return nuevo_camino, orden_visita
                cola.append([vecino, nuevo_camino])
    return None, orden_visita

def dfs(grafo, inicio, fin):
    if inicio not in grafo:
        return None, []
    if inicio == fin:
        return [inicio], []
    visitados    = set()
    orden_visita = []
    resultado    = [None]
    def _dfs(nodo, camino):
        if resultado[0]:
            return
        visitados.add(nodo)
        orden_visita.append(nodo)
        if nodo == fin:
            resultado[0] = camino[:]
            return
        for vecino in grafo[nodo]:
            if vecino not in visitados:
                camino.append(vecino)
                _dfs(vecino, camino)
                if resultado[0]:
                    return
                camino.pop()
    _dfs(inicio, [inicio])
    return resultado[0], orden_visita

def mostrar_resultado(grafo, camino, orden_visita, algoritmo, inicio, fin):
    print(f"\n### {algoritmo}")
    print(f"### Origen  -> {inicio}")
    print(f"### Destino -> {fin}")
    print(f"\n### Nodos visitados ({len(orden_visita)})\n")
    for i, n in enumerate(orden_visita, 1):
        fin_linea = "\n" if i % 4 == 0 else ""
        print(f"    {i:>3}. {n:<30}", end=fin_linea)
    print()
    if camino:
        print(f"\n### Ruta encontrada")
        print(f"### {len(camino)} estaciones\n")
        linea_actual = None
        for i, est in enumerate(camino):
            linea = grafo[est].get(camino[i+1], "?") if i < len(camino) - 1 else linea_actual or "?"
            if linea != linea_actual:
                if linea_actual:
                    print(f"\n  [transbordo -> {linea}]")
                linea_actual = linea
                print(f"\n### [{linea}]")
            print(f"  {est}")
        print(f"\nTotal estaciones recorridas : {len(camino)}")
        print(f"Total nodos explorados      : {len(orden_visita)}")
    else:
        print("No se encontro ruta entre las estaciones indicadas.")
    print()

def elegir_estacion(grafo, prompt):
    estaciones = list(grafo.keys())
    while True:
        texto = input(prompt).strip()
        if not texto:
            print("  Escribe al menos un caracter.\n")
            continue
        if texto in grafo:
            return texto
        matches = [e for e in estaciones if texto.lower() in e.lower()]
        if not matches:
            print(f"  No se encontro '{texto}'. Intenta de nuevo.\n")
            continue
        if len(matches) == 1:
            print(f"  -> Se selecciono: {matches[0]}")
            return matches[0]
        print("Varias coincidencias\n")
        for i, m in enumerate(matches, 1):
            print(f"    {i}. {m}")
        sel = input("\n  Elige numero: ").strip()
        if sel.isdigit() and 1 <= int(sel) <= len(matches):
            return matches[int(sel)-1]
        print("  Error.\n")

def menu():
    os.system("cls" if os.name == "nt" else "clear")
    print(BANNER)
    grafo = cargar_grafo()
    print(f"Red cargada: {len(grafo)} estaciones\n")

    while True:
        print("MENU")
        print("  1. Ver lista de adyacencia")
        print("  2. BFS - busqueda en anchura")
        print("  3. DFS - busqueda en profundidad")
        print("  0. Salir")

        try:
            opcion = input("\n  Opcion: ").strip()
        except KeyboardInterrupt:
            print("\n")
            break

        if opcion == "0":
            print("\n Adios.\n")
            break

        elif opcion == "1":
            try:
                mostrar_adyacencia(grafo)
                input("> ")
            except KeyboardInterrupt:
                print("\n")

        elif opcion in ("2", "3"):
            algo = "BFS" if opcion == "2" else "DFS"
            print(f"\n### {algo}\n")
            try:
                inicio = elegir_estacion(grafo, "  Nodo S (origen) : ")
                fin    = elegir_estacion(grafo, "  Nodo F (destino): ")
                if inicio == fin:
                    print("  El origen y destino son iguales.\n")
                    continue
                fn = bfs if opcion == "2" else dfs
                camino, orden = fn(grafo, inicio, fin)
                mostrar_resultado(grafo, camino, orden, algo, inicio, fin)
                input("> ")
            except KeyboardInterrupt:
                print("\n")

        else:
            print(" Error.\n")

        os.system("cls" if os.name == "nt" else "clear")
        print(BANNER)

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n")