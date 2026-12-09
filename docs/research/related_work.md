# Related work

Toshio et al. use confidence from a weak decoder to trigger a stronger one. This directly anticipates the switching idea. Their accuracy/speed trade-off motivates a stricter endpoint that counts a correct result arriving after the budget as operationally unsuccessful. [Decoder Switching](https://arxiv.org/abs/2510.25222)

Elastic decoding studies resource pooling and bursty demand. A serial stream of independent simulated memory experiments can characterize conditional service cost but cannot answer pool-sizing or queue-stability questions. [EuroSys paper](https://pages.cs.wisc.edu/~amolavi/files/eurosys26.pdf)

Local pre-decoding followed by a global algorithm is established under circuit-level noise. The Backline Ising demo implements that composition with actual placement. The local study asks about selecting whole decoders and charging its observed overhead. [Local and global decoders](https://arxiv.org/abs/2208.01178) · [Backline demonstration](https://www.pennylane.ai/demos/backline-ising-decoders)

Sparse blossom provides an efficient reference matching decoder. Fast matching on sparse inputs makes low-overhead static dispatch a credible competitor. The recent hierarchy survey distinguishes resource hierarchies from code hierarchies and emphasizes latency to a usable result. [Sparse Blossom](https://arxiv.org/abs/2303.15933) · [Hierarchical Decoding](https://arxiv.org/abs/2611.16271)
