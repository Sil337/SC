<div align="center">
 
# SPARTACO — Teoría Toroidal Aritmética Coacoplada

</div>

**Autor e impulsor de la investigación:** Ilver Villasmil<br>
**Fecha:** 6 de diciembre de 2026<br>
**TEORÍA:** T-TAC<br>
**Estado:** investigación matemática y experimental en desarrollo

## 1. Contexto y origen

La investigación nace de una pregunta: ¿existe una organización geométrica subyacente en las relaciones del universo numérico que podamos hacer visible, estudiar y aprovechar computacionalmente?

Al explorar la representación espacial determinista de los enteros en el laboratorio de SPARTACO, observamos que las familias aritméticas cambian de orientación al modificar las dimensiones de la cuadrícula. Aparecen alineaciones, diagonales, alternancias y periodicidades. Los números conservan su identidad y sus relaciones de divisibilidad; lo que cambia es la forma espacial en que estas se manifiestan.

Esta observación motiva la extensión de la representación plana hacia espacios toroidales, cúbicos y cuadráticos coacoplados. No se trata de dibujar números arbitrariamente, sino de establecer correspondencias exactas entre identidad aritmética, posición y relaciones estructurales.

## 2. Planteamiento científico

La hipótesis de trabajo es que las relaciones aritméticas admiten representaciones geométricas exactas y coacopladas, y que ciertas elecciones de geometría pueden revelar regularidades útiles para reducir operaciones computacionales.

La expresión «geometría oculta del universo numérico» designa aquí las regularidades aritméticas que se hacen observables mediante una representación espacial. No presupone una geometría universal única ni una correspondencia física con el universo material.

La investigación distingue tres niveles: las identidades matemáticas demostrables, las decisiones de representación y las hipótesis que requieren experimentación.

## 3. Geometrías coacopladas

*   **Toroide generador:** organiza primos conocidos y permite estudiar sus incidencias, residuos y relaciones periódicas.
*   **Toroide de dominio:** representa las posiciones de un dominio finito mediante direccionamiento reversible.
*   **Cubo:** organiza volumétricamente un intervalo de enteros.
*   **Superficies cuadráticas:** representan las seis caras, capas interiores y secciones discretas del cubo.
*   **Centro y capas concéntricas:** permiten estudiar frontera, interior, crecimiento y simetría.

Las geometrías comparten identidades numéricas, no necesariamente una misma cardinalidad. Un toroide que contiene exclusivamente primos no es biyectivo con un cubo que contiene todos los enteros. Las proyecciones modulares de primos gigantes también pueden producir colisiones, que deben conservarse explícitamente.

## 4. Fundamentos matemáticos

Sea B un entero positivo y L el origen del dominio cúbico. Para 0 ≤ x,y,z < B:

$$
n=L+x+By+B^2z.
$$

La división euclidiana proporciona una inversa única. El dominio contiene B³ enteros y puede descomponerse en B capas disjuntas de B² posiciones.

Para B ≥ 2, la frontera y el interior satisfacen:

$$
I(B)=(B-2)^3,\qquad S(B)=B^3-(B-2)^3=6B^2-12B+8.
$$

En particular, el cubo de lado 3 contiene una posición interior y 26 exteriores: las proporciones 1/27 y 26/27 que motivaron el estudio de las capas concéntricas. Para lados impares B=2r+1:

$$
(2r+1)^3=1+\sum_{k=1}^{r}(24k^2+2).
$$

La reflexión central satisface n+n’=2L+B³−1. El crecimiento recursivo B₀=p, Bₖ₊₁=Bₖ³ produce Bₖ=p^(3^k).

### Incidencia modular

Para un primo p, la divisibilidad de una posición cúbica equivale a:

$$
x+By+B^2z\equiv-L\pmod p.
$$

Si B es congruente con 0, 1 o −1 módulo p, la relación adopta respectivamente las formas x, x+y+z o x−y+z, congruentes con −L. Esto explica la dependencia de la orientación espacial respecto de la dimensión elegida.

En la sección discreta x=y, la ecuación se convierte en:

$$
(B+1)x+B^2z\equiv-L\pmod p.
$$

Si B≡−1 módulo p, basta la condición z≡−L módulo p. Esta reducción es exacta y ejemplifica la posibilidad de simplificar una relación mediante la elección de una sección.

### Acoplamiento y órbitas

Un toroide de dominio con B columnas y B² filas admite la transformación u=x, v=y+Bz. Su inversa es x=u, y=v mod B, z=⌊v/B⌋.

En un dominio cíclico de capacidad M, el desplazamiento +q tiene M/mcd(M,q) posiciones por órbita y mcd(M,q) órbitas disjuntas. El cierre modular no debe confundirse con una continuidad visual arbitraria.

### Familias factoriales y primoriales

Para un primo q, sea W_q el producto de los primos menores que q. La familia de compuestos de menor factor primo q es:

$$
\mathcal F_q=\{qk:k\ge q,\ \gcd(k,W_q)=1\}.
$$

A partir de q², su patrón tiene período qW_q y ocupación φ(W_q) por período completo. La ocupación de intervalos puede evaluarse mediante inversión de Möbius. Para primoriales sucesivos P_j que dividen P_{j+1}, se conserva la proyección:

$$
(n\bmod P_{j+1})\bmod P_j=n\bmod P_j.
$$

Estas identidades se deducen de la división euclidiana, el conteo discreto, la aritmética modular y la factorización. Su integración constituye el objeto de investigación; no se reivindican como descubrimientos inéditos de las identidades clásicas individuales.

### Reducción simultánea de incidencias primoriales

Si tenemos una dimensión cúbica divisible por un primorial:

$$
P=\prod_{i=1}^{k}p_i
$$

Entonces, simultáneamente para todos los primos que componen ese primorial:

$$
n\equiv L+x\pmod{p_i}
$$

Y, más generalmente:

$$
n\equiv L+x\pmod P
$$

Esto significa que podemos determinar la incidencia de todos esos factores primos mediante una sola coordenada del cubo.

$$
\gcd(n,P)=\gcd(L+x,P)
$$

Identidad exacta cuando P divide a B. La clasificación respecto de los factores de P permanece constante a lo largo de las otras dos dimensiones. Esto proporciona una línea de investigación concreta: determinar qué configuraciones geométricas permiten concentrar la mayor cantidad de información aritmética en el menor número de dimensiones. La identidad es demostrable directamente; su aprovechamiento computacional es lo que debemos experimentar.

## 5. Significado computacional

La geometría puede funcionar como una vía de acceso a información aritmética, además de como representación visual. Cuando una relación admite direccionamiento directo, una cardinalidad cerrada o una reducción dimensional, podemos evitar determinados recorridos y almacenamientos.

El principio de investigación es no buscar lo que puede localizarse, no enumerar lo que puede contarse exactamente, no almacenar lo que puede deducirse y no recalcular lo que puede reutilizarse.

La reducción algebraica de una operación no equivale automáticamente a una aceleración global: deben medirse tiempo, memoria y coste de precisión arbitraria frente a métodos de referencia.

## 6. Integración con SPARTACO

T-TAC se concibe como una extensión independiente en modules/ttac/, accesible desde una pestaña Teoría Toroidal junto a Laboratorio. El HTML actúa como punto de entrada. Los motores originales conservan su autoridad y se consultan mediante enlaces y adaptadores no invasivos.

T-RNAVE aporta el direccionamiento espacial; T-PART, la clasificación por menor factor primo; T-POT, la ocupación; T-JFM, el análisis factorial; y T-CAO, la confrontación de resultados. Los certificados JSON existentes en modules/certificates/ permiten recuperar identidades primas y evidencia, utilizando el verificador original como autoridad de certificación. La memoria UIS suministra información, no sustituye la autoridad matemática.

La representación de primos de precisión arbitraria debe conservar la identidad completa y su procedencia. Un residuo modular no identifica por sí solo un primo ni acredita su primalidad.

## 7. Laboratorio experimental

La interfaz debe permitir rotar, pausar, ampliar, separar caras y capas, seleccionar enteros y cambiar dimensiones. La cámara no modifica la matemática. Los cambios estructurales deben actualizar las relaciones correspondientes sin perder la identidad seleccionada.

La agenda experimental comprende orientación modular, incidencias primas, intersecciones, ocupación de caras y diagonales, simetría, capas concéntricas, órbitas, proyección primorial, crecimiento recursivo, verificación cruzada y rendimiento.

Cada experimento debe registrar parámetros exactos, ecuaciones, resultados, método de contraste y versión del motor. Las representaciones agregadas deben distinguir cardinalidad exacta, densidad y contraste gráfico. Una celda agregada representa una región, no un entero individual.

## 8. Preguntas abiertas

*   ¿Qué dimensiones favorecen reducciones exactas de las relaciones aritméticas?
*   ¿Qué patrones permanecen invariantes al transformar una geometría en otra?
*   ¿Qué información puede reutilizarse entre capas y niveles primoriales?
*   ¿Qué relaciones entre simetría y primalidad pueden establecerse y cuáles son únicamente observaciones experimentales?
*   ¿Qué ventajas computacionales se mantienen al aumentar la precisión y el dominio?

No se presupone que los primos formen una distribución periódica global ni que una figura geométrica constituya por sí sola una prueba de primalidad.

## 9. Propósito científico

SPARTACO propone un entorno donde la matemática determina la geometría, la geometría hace observables las relaciones y la experimentación permite contrastarlas. La finalidad es estudiar la estructura del universo numérico desde perspectivas complementarias, con exactitud, reproducibilidad y apertura a la falsación.

## 10. Implicaciones científicas

La teoría y su implementación abren líneas de investigación con impacto directo en varias disciplinas:

*   Reducción dimensional de relaciones aritméticas.
*   Compresión estructural de información matemática.
*   Reutilización de clasificaciones entre superficies y volúmenes.
*   Predicción analítica de patrones espaciales.
*   Exploración modular de primos de precisión arbitraria.
*   Formulación de nuevas hipótesis mediante experimentación geométrica.
*   Desarrollo de métodos de cálculo basados en invariantes.



## Conclusiones y Perspectivas Futuras

Tradicionalmente, el método científico y computacional emplea la matemática para construir y describir geometrías. Sin embargo, este proyecto propone y explora un enfoque complementario: **utilizar la geometría como un mecanismo de exploración estructural, identificación y deducción de relaciones matemáticas subyacentes, mediante correspondencias aritméticas exactas.**

### Evidencia Algebraica de la Correspondencia Geo-Aritmética

Tomemos como ejemplo el modelo de nuestro cubo tridimensional, definido por la ecuación:

$$
n = L + x + By + B^2z
$$

En este marco, una propiedad fundamental de la teoría de números, como lo es la divisibilidad por un número primo \(p\), se transforma directamente en una condición de incidencia espacial:

$$
x + By + B^2z \equiv -L \pmod p
$$

Bajo ciertas condiciones de configuración (donde \(B \equiv 0\)), la expresión tridimensional colapsa a una condición unidimensional exacta:

$$
x \equiv -L \pmod p
$$

Este fenómeno resulta de especial relevancia científica porque la reducción dimensional y la transformación de la propiedad **no dependen de aproximaciones estadísticas ni de heurísticas empíricas**. Se trata de una **consecuencia algebraica necesaria**, lo que garantiza la preservación de la integridad del dato original.

### Los Cuatro Principios Fundacionales de T-TAC

A raíz de estas observaciones, se propone la incorporación de cuatro principios rectores en el documento fundacional del proyecto T-TAC:

1. **Principio de Conservación:** La identidad aritmética permanece estrictamente invariable ante transformaciones geométricas.
2. **Principio de Manifestación:** Una misma relación aritmética puede adquirir diferentes expresiones espaciales, dependiendo del sistema de representación elegido.
3. **Principio de Reducción:** Determinadas configuraciones geométricas tienen la capacidad de reducir la dimensionalidad de un problema aritmético complejo, sin perder la información relevante necesaria para su resolución.
4. **Principio de Coacoplamiento Aritmético:** Diferentes espacios geométricos pueden intercambiar información matemática mediante identidades compartidas y transformaciones exactas, sin alterar la naturaleza aritmética de los objetos representados.

| Principio | Función |
| :--- | :--- |
| Conservación | Preserva la identidad. |
| Manifestación | Revela las relaciones. |
| Reducción | Simplifica las condiciones matemáticas. |
| Coacoplamiento | Permite compartir información entre geometrías. |

Mientras que los tres primeros principios pueden formalizarse rigurosamente a través de nuestras correspondencias exactas ya establecidas, el tercer y cuarto principio cuentan con ejemplos algebraicos concretos que demuestran su viabilidad, aunque su alcance general y sus beneficios computacionales representan una de las líneas de investigación más prometedoras a futuro.

### El Verdadero Potencial de SPARTACO

La mayor virtud de este proyecto trasciende la creación de una herramienta para resolver problemas ya conocidos. Estamos construyendo un instrumento metodológico diseñado para **formular nuevas preguntas que aún no nos hemos planteado**.

En este sentido, SPARTACO no es solo un software; está llamado a convertirse en un **entorno de experimentación sobre la organización geométrica del universo numérico**. Este es, sin duda, un objetivo científico de primer orden que justifica y merece plenamente su desarrollo continuo.

> **Los números son representaciones; sus relaciones generan la geometría, y la computación es la herramienta que nos permite hacerla visible.
— Ilver Villasmil, SPARTACO, 2026.**
