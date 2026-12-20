# How much of the gain survives an audit?

Classification gains count correct answers. Housing gains are reductions in summed squared error assuming labels and predictions in [0, 5.01]. A nonpositive floor leaves the outcome uncertain. It does not establish that Thinking loses.

| Dataset | Mode | Initial gain | Safe edits | Floor at 2 | Floor at 5 |
|---|---|---|---|---|---|
| covertype | medium | 9 | 4 | 5 | -1 |
| adult | medium | 3 | 1 | -1 | -7 |
| california-housing | mini | 4.474 | 0 | -95.927 | -246.527 |
| california-housing | micro | 4.474 | 0 | -95.927 | -246.527 |
| california-housing | medium | 4.475 | 0 | -95.926 | -246.526 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/guard/) · [Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)
