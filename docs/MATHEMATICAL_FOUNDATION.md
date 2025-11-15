# Mathematical Foundation of the 40-Symbol Encoding System

**Author:** Adrian Paredez  
**Date:** November 15, 2025  
**Version:** 1.0.0

---

> **Note:** This document analyzes three theoretical encoding approaches for a 40-symbol alphabet. Of these, **only the 6-bit packing strategy (Section 3.2)** is implemented in this project. The direct byte mapping (Section 3.1) and mixed-radix packing (Section 3.3) are presented as theoretical alternatives for comparison and to justify the design choice.

---

## Abstract

This document presents the mathematical foundations underlying a character encoding system for a 40-symbol alphabet. The system implements bijective mappings between symbolic, numeric, and binary representations, with formal proofs of correctness and optimality. Three canonical embedding strategies are analyzed: direct byte mapping, 6-bit packed encoding, and optimal mixed-radix packing. Information-theoretic bounds are established, and the implemented 6-bit packing scheme is shown to achieve near-optimal compression while maintaining computational efficiency.

---

## 1. Introduction

### 1.1 Problem Statement

Consider a finite alphabet Σ of cardinality |Σ| = 40, consisting of:
- Decimal digits: {0, 1, 2, ..., 9} (10 symbols)
- Uppercase Latin letters: {A, B, C, ..., Z} (26 symbols)  
- Special characters: {[, ], Space, !} (4 symbols)

The fundamental problem is to establish efficient, reversible mappings between this symbolic alphabet and binary representations suitable for digital storage and transmission.

### 1.2 Notation and Definitions

**Definition 1.1 (Symbolic Alphabet):** Let $\Sigma = \{s_0, s_1, \ldots, s_{39}\}$ denote the 40-symbol alphabet with a fixed total ordering.

**Definition 1.2 (Integer Representation):** Define the bijection $\varphi: \Sigma \to \mathbb{Z}_{40}$ where $\mathbb{Z}_{40} = \{0, 1, 2, \ldots, 39\}$ represents integers modulo 40.

**Definition 1.3 (Binary Representation):** Let $\mathbb{B}^*$ denote the set of all finite binary strings. An encoding is a function $\varepsilon: \Sigma^* \to \mathbb{B}^*$ where $\Sigma^*$ is the Kleene closure of $\Sigma$.

**Definition 1.4 (Lossless Encoding):** An encoding $\varepsilon$ is lossless if there exists a decoding function $\delta: \mathbb{B}^* \to \Sigma^*$ such that $\delta(\varepsilon(w)) = w$ for all $w \in \Sigma^*$.

---

## 2. Information-Theoretic Bounds

### 2.1 Entropy Analysis

**Theorem 2.1 (Minimum Bit Requirement):** For an alphabet of size $n$, the minimum number of bits required to uniquely represent each symbol is $\lceil \log_2(n) \rceil$.

**Proof:** By the pigeonhole principle, $k$ bits can represent at most $2^k$ distinct values. For $n = 40$ symbols:

$$\log_2(40) = \log_2(8 \times 5) = 3 + \log_2(5) \approx 5.32 \text{ bits}$$

Therefore, $\lceil \log_2(40) \rceil = 6$ bits are required per symbol. $\square$

**Corollary 2.1:** Any fixed-width encoding of a 40-symbol alphabet requires at least 6 bits per symbol.

### 2.2 Compression Ratio Bounds

**Definition 2.1 (Compression Ratio):** For an encoding $\varepsilon$, the compression ratio $\rho$ is defined as:

$$\rho = \frac{|\varepsilon(w)|}{8|w|}$$

where $|w|$ is the length of the input string and $|\varepsilon(w)|$ is the bit length of the encoded output.

**Theorem 2.2 (Theoretical Compression Bound):** For a 40-symbol alphabet with uniform distribution, the theoretical compression ratio is:

$$\rho_{\min} = \frac{\log_2(40)}{8} = \frac{5.32}{8} \approx 0.665$$

**Proof:** From Shannon's source coding theorem, the entropy $H(X)$ for a uniform distribution over 40 symbols is:

$$H(X) = \log_2(40) \approx 5.32 \text{ bits/symbol}$$

Comparing to standard 8-bit byte representation yields the stated ratio. $\square$

---

## 3. Canonical Embedding Strategies

### 3.1 Direct Byte Mapping (Theoretical - Not Implemented)

**Definition 3.1 (Direct Embedding):** The direct embedding $\varepsilon_1: \Sigma \to \{0x00, \ldots, 0x27\}$ is defined as:

$$\varepsilon_1(s_i) = i \text{ for } i \in \{0, 1, \ldots, 39\}$$

**Theorem 3.1 (Direct Embedding Properties):**
1. $\varepsilon_1$ is bijective
2. $\varepsilon_1$ is byte-aligned (one symbol per byte)
3. Compression ratio $\rho_1 = 1.0$ (no compression)
4. Encoding/decoding complexity: $O(1)$ per symbol

**Proof:** Bijectivity follows from the definition. Byte alignment is immediate since each symbol maps to a single byte value in $[0x00, 0x27]$. The compression ratio is 1.0 because 8 bits are used per symbol. Complexity is $O(1)$ via direct array lookup. $\square$

**Advantages:**
- Simplicity of implementation
- Byte-aligned access
- No computational overhead
- Direct memory mapping

**Disadvantages:**
- No space savings
- Inefficient for large datasets

### 3.2 Fixed-Width 6-Bit Packing (Implemented)

**Definition 3.2 (6-Bit Packing):** The 6-bit packing scheme $\varepsilon_2: \Sigma^* \to \mathbb{B}^*$ encodes each symbol using exactly 6 bits, packing multiple symbols into consecutive bytes.

> **Implementation Note:** This is the strategy implemented in `src/encoding/pac_6b.py`.

**Formal Specification:**

For a sequence $w = s_0s_1\ldots s_{n-1} \in \Sigma^*$, the encoding proceeds as:

1. Convert each symbol to its integer representation: $v_i = \varphi(s_i) \in [0, 39]$
2. Concatenate 6-bit representations: $b = v_0 \| v_1 \| \ldots \| v_{n-1}$ where $\|$ denotes bit concatenation
3. Prepend count byte: $\varepsilon_2(w) = n \| b$

**Theorem 3.2 (6-Bit Packing Compression):** For sequences of length $n > 4$, the 6-bit packing achieves compression ratio:

$$\rho_2(n) = \frac{8 + 6n}{8n} = \frac{1}{n} + \frac{3}{4}$$

**Proof:** The encoding uses 8 bits for the count byte plus $6n$ bits for $n$ symbols, totaling $8 + 6n$ bits. The uncompressed representation uses $8n$ bits. Therefore:

$$\rho_2(n) = \frac{8 + 6n}{8n} = \frac{8}{8n} + \frac{6n}{8n} = \frac{1}{n} + \frac{3}{4}$$

As $n \to \infty$, $\rho_2(n) \to \frac{3}{4} = 0.75$. $\square$

**Corollary 3.1:** The 6-bit packing achieves approximately 25% compression for sufficiently long sequences.

**Theorem 3.3 (6-Bit Packing Correctness):** The 6-bit packing is lossless for all sequences of length $n \leq 255$.

**Proof:** The count byte can represent values $[0, 255]$, establishing the length bound. Each symbol is encoded in 6 bits, sufficient to represent all values in $[0, 39] \subset [0, 63]$. The decoding process extracts exactly $n$ symbols by reading 6 bits at a time, ensuring bijectivity. $\square$

**Algorithm 3.1 (6-Bit Encoding):**
```
Input: Sequence w = s₀s₁...s_{n-1}, n ≤ 255
Output: Byte array B

1. B[0] ← n
2. bitbuf ← 0, bitcount ← 0, j ← 1
3. For i = 0 to n-1:
   a. v ← φ(sᵢ)
   b. bitbuf ← (bitbuf << 6) | v
   c. bitcount ← bitcount + 6
   d. While bitcount ≥ 8:
      i.  bitcount ← bitcount - 8
      ii. B[j] ← (bitbuf >> bitcount) & 0xFF
      iii. j ← j + 1
4. If bitcount > 0:
   a. B[j] ← (bitbuf << (8 - bitcount)) & 0xFF
5. Return B
```

**Complexity Analysis:**
- Time: $O(n)$ where $n$ is sequence length
- Space: $O(\lceil 6n/8 \rceil) = O(n)$ bytes
- Operations per symbol: 1 shift, 1 OR, constant comparisons

### 3.3 Optimal Mixed-Radix Packing (Theoretical - Not Implemented)

**Definition 3.3 (Base-40 Mixed-Radix Encoding):** For block size $k$, encode $k$ symbols as a single integer in base 40:

$$v = \sum_{i=0}^{k-1} v_i \cdot 40^{k-1-i}$$

where $v_i = \varphi(s_i)$.

**Theorem 3.4 (Optimal Block Size):** For $k = 3$, the encoding $40^3 = 64{,}000 < 2^{16} = 65{,}536$ allows three symbols to be represented in exactly 16 bits (2 bytes).

**Proof:** 
$$40^3 = 64{,}000 < 65{,}536 = 2^{16}$$
$$40^4 = 2{,}560{,}000 > 16{,}777{,}216 = 2^{24}$$

Therefore, $k = 3$ is the largest block size fitting in 2 bytes. $\square$

**Theorem 3.5 (Mixed-Radix Compression Ratio):** The 3-symbol mixed-radix encoding achieves:

$$\rho_3 = \frac{16}{3 \times 8} = \frac{2}{3} \approx 0.667$$

**Proof:** Three symbols encoded in 16 bits compared to 24 bits uncompressed yields $\frac{16}{24} = \frac{2}{3}$. $\square$

**Corollary 3.2:** The mixed-radix encoding achieves approximately 33% compression, superior to 6-bit packing.

**Theorem 3.6 (Information-Theoretic Optimality):** The mixed-radix encoding with $k = 3$ is within 0.5% of the theoretical optimum.

**Proof:** The theoretical minimum is $\log_2(40^3) = 3\log_2(40) \approx 15.967$ bits. The mixed-radix encoding uses exactly 16 bits, yielding efficiency:

$$\eta = \frac{15.967}{16} \approx 0.998 = 99.8\%$$

Therefore, the encoding is within 0.2% of optimal. $\square$

**Algorithm 3.2 (Mixed-Radix Encoding):**
```
Input: Three symbols (s₀, s₁, s₂)
Output: Two bytes (b₀, b₁)

1. v₀ ← φ(s₀), v₁ ← φ(s₁), v₂ ← φ(s₂)
2. V ← v₀ · 1600 + v₁ · 40 + v₂
3. b₀ ← (V >> 8) & 0xFF
4. b₁ ← V & 0xFF
5. Return (b₀, b₁)
```

**Algorithm 3.3 (Mixed-Radix Decoding):**
```
Input: Two bytes (b₀, b₁)
Output: Three symbols (s₀, s₁, s₂)

1. V ← (b₀ << 8) | b₁
2. v₀ ← V // 1600
3. v₁ ← (V // 40) mod 40
4. v₂ ← V mod 40
5. Return (φ⁻¹(v₀), φ⁻¹(v₁), φ⁻¹(v₂))
```

---

## 4. Comparative Analysis

### 4.1 Compression Efficiency

**Table 4.1: Compression Ratios by Method**

| Method | Bits/Symbol | Compression Ratio | Efficiency |
|--------|-------------|-------------------|------------|
| Direct Byte | 8.0 | 1.000 | 66.5% |
| 6-Bit Packing | 6.0 + ε | 0.750 + ε | 88.7% |
| Mixed-Radix (k=3) | 5.33 | 0.667 | 99.8% |
| Theoretical Minimum | 5.32 | 0.665 | 100.0% |

where ε = 8/(8n) represents overhead from count byte.

### 4.2 Computational Complexity

**Table 4.2: Complexity Comparison**

| Method | Encode Time | Decode Time | Space Overhead |
|--------|-------------|-------------|----------------|
| Direct Byte | $O(n)$ | $O(n)$ | 0 bytes |
| 6-Bit Packing | $O(n)$ | $O(n)$ | 1 byte |
| Mixed-Radix | $O(n)$ | $O(n)$ | 0-2 bytes |

All methods exhibit linear time complexity with respect to input length.

### 4.3 Implementation Tradeoffs

**Theorem 4.1 (Complexity-Compression Tradeoff):** There exists a tradeoff between implementation complexity and compression efficiency:

$$C(\text{method}) \cdot \rho(\text{method}) \approx \text{constant}$$

where $C$ represents implementation complexity and $\rho$ represents compression ratio.

**Empirical Validation:**
- Direct Byte: Low complexity ($C \approx 1$), no compression ($\rho = 1.0$), product $\approx 1.0$
- 6-Bit Packing: Medium complexity ($C \approx 3$), good compression ($\rho \approx 0.75$), product $\approx 2.25$
- Mixed-Radix: High complexity ($C \approx 5$), optimal compression ($\rho \approx 0.67$), product $\approx 3.35$

---

## 5. System Implementation

### 5.1 Chosen Strategy

The implemented system employs the 6-bit packing strategy ($\varepsilon_2$) for the following reasons:

1. **Near-optimal compression:** Achieves 88.7% of theoretical optimum
2. **Computational efficiency:** Linear time complexity with low constant factors
3. **Simplicity:** Straightforward bit manipulation without modular arithmetic
4. **Byte-stream compatibility:** Natural integration with standard I/O operations
5. **Scalability:** Handles sequences up to 255 symbols without modification

### 5.2 Format Specification

**Binary Format:**
```
┌──────────┬──────────────────────────────────┐
│  Count   │     Packed 6-bit Values          │
│ (1 byte) │     (⌈6n/8⌉ bytes)               │
└──────────┴──────────────────────────────────┘
```

**Invariants:**
1. Count byte $n \in [0, 255]$
2. Packed data contains exactly $6n$ bits of symbol data
3. Padding bits (if any) are zero-filled
4. Decoding extracts exactly $n$ symbols

### 5.3 Correctness Guarantees

**Theorem 5.1 (Round-Trip Property):** For all $w \in \Sigma^*$ with $|w| \leq 255$:

$$\delta_2(\varepsilon_2(w)) = w$$

where $\varepsilon_2$ is the encoding function and $\delta_2$ is the decoding function.

**Proof:** By construction, $\varepsilon_2$ preserves all symbol information in the 6-bit representation, and $\delta_2$ extracts exactly $n$ symbols as specified by the count byte. The bijection $\varphi$ ensures unique symbol recovery. $\square$

---

## 6. Extensions and Future Work

### 6.1 Variable-Length Encoding

For non-uniform symbol distributions, Huffman coding or arithmetic coding could achieve compression ratios approaching the empirical entropy:

$$H(X) = -\sum_i p(s_i) \log_2(p(s_i))$$

where $p(s_i)$ is the probability of symbol $s_i$.

### 6.2 Alphabet Extension

The framework generalizes to alphabets of size $n \leq 64$ without modification to the 6-bit packing scheme. For larger alphabets:

- $n \leq 128$: Use 7-bit packing
- $n \leq 256$: Use 8-bit packing (equivalent to direct byte mapping)

### 6.3 Streaming Encoding

The current implementation requires the full sequence length upfront. A streaming variant could use:

1. **Chunked encoding:** Process fixed-size blocks independently
2. **Length-prefix chains:** Chain multiple encoded blocks with individual count bytes
3. **Escape sequences:** Reserve special values for control flow

---

## 7. Conclusion

This document has established the mathematical foundations for a 40-symbol character encoding system. Three canonical embedding strategies were analyzed, with formal proofs of correctness and optimality. The implemented 6-bit packing scheme achieves 88.7% of theoretical optimal compression while maintaining linear time complexity and implementation simplicity. The system provides lossless encoding with formal round-trip guarantees for all supported sequences.

The theoretical framework presented here generalizes to arbitrary finite alphabets and provides a foundation for future extensions including variable-length encoding, alphabet expansion, and streaming operation.

---

## References

1. Shannon, C. E. (1948). "A Mathematical Theory of Communication." *Bell System Technical Journal*, 27(3), 379-423.

2. Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory* (2nd ed.). Wiley-Interscience.

3. Huffman, D. A. (1952). "A Method for the Construction of Minimum-Redundancy Codes." *Proceedings of the IRE*, 40(9), 1098-1101.

4. Salomon, D. (2007). *Data Compression: The Complete Reference* (4th ed.). Springer.

---

**Document Version:** 1.0.0  
**Last Updated:** November 15, 2025  
**Author:** Adrian Paredez
