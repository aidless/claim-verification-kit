; Bounded instance from the frozen spec:
; - x is an unsigned 8-bit value: 0 <= x <= 255
; - n is an integer with 0 <= n <= 7
; - claim: if (x >> n) = 0 then x < 2^n
; Refutation: assert the input constraints, the hypothesis, and the negated conclusion.

(declare-const x (_ BitVec 8)) ; unsigned 8-bit x
(declare-const n Int)          ; integer n, constrained to 0..7 below

(assert (and (<= 0 n) (<= n 7)))

; For n in 0..7, 2^n fits in 8 bits.
(define-fun pow2bv ((k Int)) (_ BitVec 8)
  (ite (= k 0) (_ bv1 8)
  (ite (= k 1) (_ bv2 8)
  (ite (= k 2) (_ bv4 8)
  (ite (= k 3) (_ bv8 8)
  (ite (= k 4) (_ bv16 8)
  (ite (= k 5) (_ bv32 8)
  (ite (= k 6) (_ bv64 8)
  (ite (= k 7) (_ bv128 8)
       (_ bv0 8))))))))))

; Hypothesis: (x >> n) = 0, using logical right shift for unsigned x.
(assert (= (bvlshr x ((_ int2bv 8) n)) (_ bv0 8)))

; Negated conclusion: x >= 2^n. Unsat means no counterexample exists.
(assert (bvuge x (pow2bv n)))

(check-sat)
