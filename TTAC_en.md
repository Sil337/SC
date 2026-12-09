<div align="center">
 
# SPARTACO — Co-Coupled Toroidal Arithmetic Theory

</div>

**Author and research promoter:** Ilver Villasmil<br>
**Date:** December 6, 2026<br>
**THEORY:** T-TAC<br>
**Status:** mathematical and experimental research in development

## 1. Context and origin

The research stems from a question: is there an underlying geometric organization in the relations of the numerical universe that we can make visible, study, and exploit computationally?

When exploring the deterministic spatial representation of integers in the SPARTACO laboratory, we observed that arithmetic families change orientation when modifying the grid dimensions. Alignments, diagonals, alternations, and periodicities appear. Numbers preserve their identity and their divisibility relations; what changes is the spatial form in which these are manifested.

This observation motivates the extension of the flat representation towards co-coupled toroidal, cubic, and quadratic spaces. It is not about drawing numbers arbitrarily, but about establishing exact correspondences between arithmetic identity, position, and structural relations.

## 2. Scientific approach

The working hypothesis is that arithmetic relations admit exact and co-coupled geometric representations, and that certain geometry choices can reveal useful regularities to reduce computational operations.

The expression "hidden geometry of the numerical universe" designates here the arithmetic regularities that become observable through a spatial representation. It does not presuppose a unique universal geometry or a physical correspondence with the material universe.

The research distinguishes three levels: demonstrable mathematical identities, representation decisions, and hypotheses that require experimentation.

## 3. Co-coupled geometries

*   **Generator toroid:** organizes known primes and allows studying their incidences, residues, and periodic relations.
*   **Domain toroid:** represents the positions of a finite domain through reversible addressing.
*   **Cube:** volumetrically organizes an interval of integers.
*   **Quadratic surfaces:** represent the six faces, inner layers, and discrete sections of the cube.
*   **Center and concentric layers:** allow studying boundary, interior, growth, and symmetry.

Geometries share numerical identities, not necessarily the same cardinality. A toroid containing exclusively primes is not bijective with a cube containing all integers. Modular projections of gigantic primes can also produce collisions, which must be explicitly preserved.

## 4. Mathematical foundations

Let B be a positive integer and L the origin of the cubic domain. For 0 ≤ x,y,z < B:

$$
n=L+x+By+B^2z.
$$

Euclidean division provides a unique inverse. The domain contains B³ integers and can be decomposed into B disjoint layers of B² positions.

For B ≥ 2, the boundary and the interior satisfy:

$$
I(B)=(B-2)^3,\qquad S(B)=B^3-(B-2)^3=6B^2-12B+8.
$$

In particular, the cube of side 3 contains one interior position and 26 exterior ones: the proportions 1/27 and 26/27 that motivated the study of concentric layers. For odd sides B=2r+1:

$$
(2r+1)^3=1+\sum_{k=1}^{r}(24k^2+2).
$$

Central reflection satisfies n+n’=2L+B³−1. Recursive growth B₀=p, Bₖ₊₁=Bₖ³ produces Bₖ=p^(3^k).

### Modular incidence

For a prime p, the divisibility of a cubic position is equivalent to:

$$
x+By+B^2z\equiv-L\pmod p.
$$

If B is congruent to 0, 1, or −1 modulo p, the relation adopts respectively the forms x, x+y+z, or x−y+z, congruent to −L. This explains the dependence of spatial orientation on the chosen dimension.

In the discrete section x=y, the equation becomes:

$$
(B+1)x+B^2z\equiv-L\pmod p.
$$

If B≡−1 modulo p, the condition z≡−L modulo p is sufficient. This reduction is exact and exemplifies the possibility of simplifying a relation by choosing a section.

### Coupling and orbits

A domain toroid with B columns and B² rows admits the transformation u=x, v=y+Bz. Its inverse is x=u, y=v mod B, z=⌊v/B⌋.

In a cyclic domain of capacity M, the displacement +q has M/gcd(M,q) positions per orbit and gcd(M,q) disjoint orbits. Modular closure should not be confused with an arbitrary visual continuity.

### Factorial and primorial families

For a prime q, let W_q be the product of primes less than q. The family of composites with smallest prime factor q is:

$$
\mathcal F_q=\{qk:k\ge q,\ \gcd(k,W_q)=1\}.
$$

From q² onwards, its pattern has period qW_q and occupation φ(W_q) per complete period. The occupation of intervals can be evaluated through Möbius inversion. For successive primorials P_j that divide P_{j+1}, the projection is preserved:

$$
(n\bmod P_{j+1})\bmod P_j=n\bmod P_j.
$$

These identities are deduced from Euclidean division, discrete counting, modular arithmetic, and factorization. Their integration constitutes the object of research; they are not claimed as unprecedented discoveries of the individual classical identities.

### Simultaneous reduction of primorial incidences

If we have a cubic dimension divisible by a primorial:

$$
P=\prod_{i=1}^{k}p_i
$$

Then, simultaneously for all primes composing that primorial:

$$
n\equiv L+x\pmod{p_i}
$$

And, more generally:

$$
n\equiv L+x\pmod P
$$

This means we can determine the incidence of all those prime factors through a single coordinate of the cube.

$$
\gcd(n,P)=\gcd(L+x,P)
$$

Exact identity when P divides B. The classification regarding the factors of P remains constant along the other two dimensions. This provides a concrete line of research: to determine which geometric configurations allow concentrating the greatest amount of arithmetic information in the fewest dimensions. The identity is directly demonstrable; its computational exploitation is what we must experiment with.

## 5. Computational significance

Geometry can function as an access route to arithmetic information, in addition to being a visual representation. When a relation admits direct addressing, a closed cardinality, or a dimensional reduction, we can avoid certain traversals and storage.

The research principle is not to search for what can be located, not to enumerate what can be counted exactly, not to store what can be deduced, and not to recalculate what can be reused.

The algebraic reduction of an operation does not automatically equal a global acceleration: time, memory, and cost of arbitrary precision must be measured against reference methods.

## 6. Integration with SPARTACO

T-TAC is conceived as an independent extension in modules/ttac/, accessible from a Toroidal Theory tab alongside Laboratory. The HTML acts as the entry point. The original engines preserve their authority and are consulted through non-invasive links and adapters.

T-RNAVE provides spatial addressing; T-PART, the classification by smallest prime factor; T-POT, the occupation; T-JFM, the factorial analysis; and T-CAO, the confrontation of results. The existing JSON certificates in modules/certificates/ allow recovering prime identities and evidence, using the original verifier as the certification authority. The UIS memory supplies information; it does not replace mathematical authority.

The representation of arbitrary precision primes must preserve the complete identity and its provenance. A modular residue does not identify a prime by itself nor accredit its primality.

## 7. Experimental laboratory

The interface must allow rotating, pausing, zooming, separating faces and layers, selecting integers, and changing dimensions. The camera does not modify the mathematics. Structural changes must update the corresponding relations without losing the selected identity.

The experimental agenda comprises modular orientation, prime incidences, intersections, occupation of faces and diagonals, symmetry, concentric layers, orbits, primorial projection, recursive growth, cross-verification, and performance.

Each experiment must record exact parameters, equations, results, contrast method, and engine version. Aggregated representations must distinguish exact cardinality, density, and graphic contrast. An aggregated cell represents a region, not an individual integer.

## 8. Open questions

*   Which dimensions favor exact reductions of arithmetic relations?
*   Which patterns remain invariant when transforming one geometry into another?
*   What information can be reused between layers and primorial levels?
*   What relations between symmetry and primality can be established and which are solely experimental observations?
*   What computational advantages are maintained when increasing precision and domain?

It is not presupposed that primes form a global periodic distribution or that a geometric figure constitutes by itself a proof of primality.

## 9. Scientific purpose

SPARTACO proposes an environment where mathematics determines geometry, geometry makes relations observable, and experimentation allows contrasting them. The purpose is to study the structure of the numerical universe from complementary perspectives, with exactness, reproducibility, and openness to falsification.

## 10. Scientific implications

The theory and its implementation open lines of research with a direct impact on several disciplines:

*   Dimensional reduction of arithmetic relations.
*   Structural compression of mathematical information.
*   Reuse of classifications between surfaces and volumes.
*   Analytical prediction of spatial patterns.
*   Modular exploration of arbitrary precision primes.
*   Formulation of new hypotheses through geometric experimentation.
*   Development of calculation methods based on invariants.



## Conclusions and Future Perspectives

Traditionally, the scientific and computational method employs mathematics to build and describe geometries. However, this project proposes and explores a complementary approach: **to use geometry as a mechanism for structural exploration, identification, and deduction of underlying mathematical relations, through exact arithmetic correspondences.**

### Algebraic Evidence of the Geo-Arithmetic Correspondence

Let us take as an example the model of our three-dimensional cube, defined by the equation:

$$
n = L + x + By + B^2z
$$

In this framework, a fundamental property of number theory, such as divisibility by a prime number \(p\), transforms directly into a spatial incidence condition:

$$
x + By + B^2z \equiv -L \pmod p
$$

Under certain configuration conditions (where \(B \equiv 0\)), the three-dimensional expression collapses to an exact one-dimensional condition:

$$
x \equiv -L \pmod p
$$

This phenomenon is of special scientific relevance because the dimensional reduction and the transformation of the property **do not depend on statistical approximations or empirical heuristics**. It is a **necessary algebraic consequence**, which guarantees the preservation of the integrity of the original data.

### The Four Foundational Principles of T-TAC

Based on these observations, the incorporation of four guiding principles into the foundational document of the T-TAC project is proposed:

1. **Principle of Conservation:** Arithmetic identity remains strictly invariable under geometric transformations.
2. **Principle of Manifestation:** The same arithmetic relation can acquire different spatial expressions, depending on the chosen representation system.
3. **Principle of Reduction:** Certain geometric configurations have the capacity to reduce the dimensionality of a complex arithmetic problem, without losing the relevant information necessary for its resolution.
4. **Principle of Arithmetic Co-Coupling:** Different geometric spaces can exchange mathematical information through shared identities and exact transformations, without altering the arithmetic nature of the represented objects.

| Principle | Function |
| :--- | :--- |
| Conservation | Preserves identity. |
| Manifestation | Reveals relations. |
| Reduction | Simplifies mathematical conditions. |
| Co-Coupling | Allows sharing information between geometries. |

While the first three principles can be rigorously formalized through our already established exact correspondences, the third and fourth principles have concrete algebraic examples that demonstrate their viability, although their general scope and computational benefits represent one of the most promising lines of research for the future.

### The True Potential of SPARTACO

The greatest virtue of this project transcends the creation of a tool to solve already known problems. We are building a methodological instrument designed to **formulate new questions that we have not yet asked ourselves**.

In this sense, SPARTACO is not just software; it is called to become an **experimentation environment on the geometric organization of the numerical universe**. This is, without a doubt, a first-order scientific objective that fully justifies and merits its continuous development.

> **Numbers are representations; their relationships generate geometry, and computation is the tool that allows us to make it visible.
— Ilver Villasmil, SPARTACO, 2026.**
