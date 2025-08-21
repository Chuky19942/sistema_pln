import re
from collections import Counter
from pathlib import Path
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from django.contrib import messages
from .forms import ArchivoForm
from .models import Archivo

TOKENIZER = re.compile(r"[\wáéíóúüñ]+", re.IGNORECASE)

def index(request):
    archivos = Archivo.objects.order_by("-subido_en")
    form = ArchivoForm()
    return render(request, "analisis/index.html", {"form": form, "archivos": archivos})

def subir_archivo(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Método no permitido")
    form = ArchivoForm(request.POST, request.FILES)
    if form.is_valid():
        obj = form.save()
        messages.success(request, "Archivo subido correctamente.")
        return redirect("index")
    else:
        archivos = Archivo.objects.order_by("-subido_en")
        return render(request, "analisis/index.html", {"form": form, "archivos": archivos})

def generar_histograma(request, pk):
    archivo = get_object_or_404(Archivo, pk=pk)
    ruta = Path(archivo.archivo.path)
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            texto = f.read()
    except UnicodeDecodeError:
        with open(ruta, "r", encoding="latin-1") as f:
            texto = f.read()

    palabras = TOKENIZER.findall(texto.lower())
    conteo = Counter(palabras)

    # Ordenar por frecuencia desc y alfabéticamente
    filas = sorted(conteo.items(), key=lambda kv: (-kv[1], kv[0]))

    return render(request, "analisis/histograma_tabla.html", {
    "archivo": archivo,
    "filas": filas,
    "total_palabras": sum(conteo.values()),
    "palabras_unicas": len(conteo),
})
