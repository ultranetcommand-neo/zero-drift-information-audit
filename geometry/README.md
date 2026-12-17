# Which joint stops the rocking?

In the 73-row drawing, removing the inverted triangle leaves a mobile upper triangle. **Two of the 666 missing positions can each stop that motion on their own.** They are positions 2 and 37 of row 38. Each connects the mobile triangle to a fixed support. Restoring any other single position leaves the upper triangle free to rock.

This is a result about an ideal planar framework. The physical assumptions below are essential. The result extends to every odd row count from 5 upward, so the behavior cannot select 73 from the other odd sizes.

## Reproduce

Run `python geometry/verify.py` from the repository root. The command recomputes all 49 odd cases from 5 through 101, tests all 22,099 individual restorations and compares the output to [results.json](results.json). Use `python geometry/verify.py --json` to print freshly computed results. The two coordinates in each repair are one-based row and position from the left.

| After adding one joint at 73 rows | Placements | Total infinitesimal degrees of freedom |
| --- | ---: | ---: |
| Either upper corner of the gap | 2 | 0 |
| Other sites along the gap boundary | 103 | 1 |
| Isolated interior joint | 561 | 3 |

The three degrees of freedom in the last row include two motions of the isolated joint. The upper body still has only its original motion.

## Model

Take an odd number of rows $n=2m+1$ with $m \ge 2$. Keep the middle row $h=m+1$. Each row $r$ has joints $(r,j)$ for $1\le j\le r$. Rigid bars connect every pair of surviving nearest neighbors. A joint has two horizontal neighbors and up to four diagonal ones, at positions $j-1,j$ one row above and $j,j+1$ one row below. Pins turn freely. Every surviving joint on row $n$ stays fixed. A restored joint follows the same rules, including the base constraint and every incident nearest-neighbor bar.

Remove all positions satisfying $r>h$ and $r-h<j\le h$. Their rows have lengths $m,m-1,\ldots,1$. This removes $T_m=m(m+1)/2$ joints. The full triangle thus splits into four copies of $T_m$ and row $h$, since $T_{2m+1}=4T_m+(m+1)$. The upper patch retains that row.

## Why exactly two positions work

**1. The supports are fixed and the upper patch is rigid.** Every joint in either lower patch rests on two fixed, nonparallel bars once the next lower row is fixed. Induction from the base fixes both patches. The same argument fixes the complete triangle before removal. The upper patch consists of nondegenerate triangles joined along shared edges. Its only possible infinitesimal motions are the three planar rigid-body motions.

**2. Two bars leave one motion.** Use scaled coordinates $X=2j-r-1$ and $Y=r-h$, so physical position is $(X/2,\sqrt{3}Y/2)$ with the vertical axis pointing down. Write scaled velocity as $(U,V)=(2v_x,2\sqrt{3}v_y)$. The linearized bar equation is

$$
\Delta X\,\Delta U + \Delta Y\,\Delta V=0.
$$

An upper rigid motion has $U=A-YR$ and $V=B+XR$. The bottom corners $(\pm m,0)$ connect to $(\pm(m+1),1)$ by the only two bars across the opening. Their constraints are

$$
A-B+mR=0,\qquad -A-B-mR=0.
$$

Hence $B=0$ and $A=-mR$. Any choice of $R$ gives a solution. The two equations have independent translation coefficients. The implicit function theorem therefore also gives a local finite rocking path, with translation determined smoothly by a sufficiently small rotation.

**3. Either corner blocks this motion.** The left missing corner $(h+1,2)$ has scaled coordinates $(-m+1,1)$. Its horizontal neighbor $(h+1,1)$ and lower neighbor $(h+2,2)$ are both fixed, and their two nonparallel bars force the new joint to stay fixed. Its new bar to the upper corner $(-m,0)$ then imposes $2mR=0$. This forces $R=0$. Reflection proves the same statement for $(h+1,h)$ on the right.

**4. No other position can block it.** Below row $h+1$ a restored point has no neighbor in the upper patch. It can stay fixed as that patch rocks. Any remaining missing position on row $h+1$ has only two neighbors in the upper patch and no link to a fixed support. It can move with the upper patch. At the minimum size $n=5$, the two corners are $(4,2)$ and $(4,3)$. The only other missing point is on the fixed base. The proof includes this case.

## Numerical cross-check

[verify.py](verify.py) constructs the bar equations for every open frame without assuming the upper patch is rigid. It removes fixed columns, skips identically zero base-to-base equations, and uses exact integer row elimination and back-substitution. For $n=73$ there are 2,035 surviving joints, 72 of them pinned. The 5,710 nontrivial equations have rank 3,925 in 3,926 coordinates. The code also checks the resulting motion against the analytic expression above.

For each trial the original equations remain in force. Restricting the new bars to the original one-dimensional kernel plus any new velocity coordinates therefore gives the exact updated nullity. Each position is restored in isolation. The script separately tests whether the old motion can persist and whether the new point itself has any free motion.

The framework omits out-of-plane motion, load capacity, gravity, contact between loose stones, elastic bending and material failure. Neither the arithmetic nor this mechanical calculation establishes textual intent.

## Explore the finite motion

After cloning or extracting the project, open [rocking.html](rocking.html) in a browser. Choose **Play motion**, then **Restore left** or **Restore right**. The animation follows the two fixed-length link constraints over a small angle. The joints return to their reference positions before a repair is added. The rank calculation supplies the proof independently of the illustration.

![Open and filled 73-row frames, followed by a detail of one corner](T73_Corner_Joints.png)
