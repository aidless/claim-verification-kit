; Team A — independent SMT-LIB 2 encoding of the frozen bounded instance.
; Input constraints: x is an unsigned 8-bit value (0 <= x <= 255), modelled as (_ BitVec 8).
; Input constraints: n is an integer with 0 <= n <= 7.
; Premise: (x >>> n) = 0.
; Goal: x < 2^n.
; Proof shape: assert constraints + premise + NEGATED goal; check-sat must be unsat.

(declare-const x (_ BitVec 8))
(declare-const n Int)

; --- input constraints ---
(assert (and (>= n 0) (<= n 7)))

; --- x >>> n, with n in 0..7 ---
(define-fun shifted () (_ BitVec 8)
  (ite (= n 0) (bvlshr x #x00)
  (ite (= n 1) (bvlshr x #x01)
  (ite (= n 2) (bvlshr x #x02)
  (ite (= n 3) (bvlshr x #x03)
  (ite (= n 4) (bvlshr x #x04)
  (ite (= n 5) (bvlshr x #x05)
  (ite (= n 6) (bvlshr x #x06)
            (bvlshr x #x07)))))))))

; --- 2^n, with n in 0..7 ---
(define-fun pow2n () (_ BitVec 8)
  (ite (= n 0) #x01
  (ite (= n 1) #x02
  (ite (= n 2) #x04
  (ite (= n 3) #x08
  (ite (= n 4) #x10
  (ite (= n 5) #x20
  (ite (= n 6) #x40
            #x80)))))))))

; --- premise ---
(assert (= shifted #x00))

; --- negated goal: NOT (x < 2^n), i.e. x >= 2^n ---
(assert (bvuge x pow2n))

(check-sat)