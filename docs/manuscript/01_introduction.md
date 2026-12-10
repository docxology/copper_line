# Read one declared allocation

A declaration that work has a budget does not answer whether recorded use and remaining commitments fit the named finite pool. A declaration that someone owns an obligation does not show the amount borne, whether attribution is protected, or whether the bearer contests it. Copper makes those two surfaces—dimensioned exposure and declared burden—readable without treating one as proof of the other.

The unit of analysis is one caller-authored snapshot with an explicit subject and review date. A pool is not a universal currency: eight person-hours and four thousand cents are different declarations, not 4,008 interchangeable resources. Even two pools naming the same unit remain separate when identity or accounting period differs. Copper therefore refuses grand totals and netting. It neither optimizes the allocation nor tells the caller what should be valued.

Ostrom's Nobel lecture discusses locally specific institutions, resource boundaries, and the distinction between resource characteristics and property-rights regimes [@ostrom2009]. Those observations motivate explicit local boundaries and actor/resource-unit declarations here. They do not establish that Copper's model is sufficient for governing common resources, that an allocation is fair, or that numerical capacity determines property rights. This manuscript does not attribute the software's interval rules to that lecture.

Copper is deliberately narrower than a financial ledger, transaction system, or generic policy platform. It reads explicitly remaining commitments rather than deriving balances from a history of payments and cancellations. A reference called “authorized” remains a caller assertion. A protected bearer remains protected. A disputed charge is not erased by dispute, and a favorable subtotal does not settle it.

## Adjacent methods and scope choices

Moore's interval arithmetic defines addition over bounded intervals [@moore1966]. Copper uses the same endpoint calculation for each admissible finite amount. Its additional semantics come from the resource keys, the exposure/proposal partition, and the completeness flag. For a partially known pool, the finite sum of known upper endpoints describes only the quantified rows. The specification's lower-bound exceedance follows from the nonnegativity of the other entries.

XBRL Dimensions defines how reporting facts carry explicit or typed dimensional context [@xbrl2012]. A reporting system could carry pool identity, unit, and period in that style and calculate the same quantities by applying Copper's admission and unknown-amount rules. The Dimensions specification supplies a representation and validation language. Copper supplies a specific arithmetic and burden contract for one snapshot.

Critical-path planning models activity dependencies to reason about schedules [@kelley1961]. It can answer when dependent work can finish given a modeled project network. Copper asks how declarations compare within an accounting period and has no activity dependency graph. A within-limit result provides no conclusion about schedule feasibility.

The Line Set admission considered typed allocation records on Black or Blue as a strong alternative to separate packaging [@lineset2026]. Either could preserve the same arithmetic given the same dimensions, quantities, and states. The architectural choice puts the dimensioned allocation API and archive schema in Copper while Black represents work coverage and Blue represents ongoing care. Witness can retain the envelope by value and Line Set binds the published vocabulary and registry. Testing usefulness with actual maintainers would require a separate study.
