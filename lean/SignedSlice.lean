import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Data.Nat.Choose.Basic

namespace SignedSlice

-- All scores in this section are doubled.
def pair (x : ℤ) := x*(x-1)
def second (b k : ℤ) := pair b + pair k + 4*k
def third (b k : ℤ) := 2*b^2-2 + pair k + 8*k
def bridge (b q : ℤ) := 2*b^2+2*b+2 + pair q + 4*q

theorem small (x y : ℤ) :
    pair (x+y) - (pair x + pair y + 2*y) = 2*y*(x-1) := by
  unfold pair
  ring

theorem oneRow (b t y : ℤ) :
    second b (t+y) - (second b t + pair y + 2*y) = 2*y*(t+1) := by
  unfold second pair
  ring

theorem twoShort (b k a : ℤ) :
    second b k - (pair (b-a) + pair (k+a) + 2*(k+a)) =
      2*(a*(b-(k+a)-1)+k) := by
  unfold second pair
  ring

theorem lastRow (b k y : ℤ) :
    third b (k+1) - (third b (k+1-y) + pair y + 2*y) =
      2*y*(k+4-y) := by
  unfold third pair
  ring

theorem splitLong (b u v : ℤ) :
    third b (u+v+1) - (second b u + second b v + 2*(b+v)) =
      2*(3+3*(u+v)+v*(u-1)) := by
  unfold third second pair
  ring

theorem splitShort (b k a : ℤ) :
    third b (k+1) - (second b (k+a) + pair (b-a) + 2*(b-a)) =
      2*(3+3*k+a*(b-1-k-a)) := by
  unfold third second pair
  ring

theorem onePenalty (b k : ℤ) :
    second (b+1) (k-1) - second b k = 2*(b-k-1) := by
  unfold second pair
  ring

theorem atTwo (b : ℤ) :
    second (b+1) (b-1) - third b 1 = 2*(b-4) := by
  unfold second third pair
  ring

theorem twoPenalty (b q : ℤ) :
    third b (q+2) - (third (b+1) q - 4*(b-1)) = 2*(6+2*q) := by
  unfold third pair
  ring

theorem doubleShort (b q t : ℤ) :
    bridge b q - (second b (q+t) + pair (b-t) + 2*(b-t) +
      2*b+2*(b-t)-2*(b-1)) = 2*t*(b-q-t) := by
  unfold bridge second pair
  ring

theorem doubleLong (b u v : ℤ) :
    bridge b (u+v) - (second b u + second b v + 2*(b+v) +
      4*b-2*(b-1)) = 2*v*(u-1) := by
  unfold bridge second pair
  ring

theorem matchedException (u v : ℤ) (hv : 0 < v) (hu : v ≤ u) :
    2*v*(u-1) = 0 ↔ u = 1 ∧ v = 1 := by
  constructor
  · intro h
    rcases mul_eq_zero.mp h with h' | h'
    · omega
    · omega
  · rintro ⟨rfl,rfl⟩
    decide

theorem doubleLast (b q y : ℤ) :
    third b (q+2) - (third b (q+1-y) + pair y + 2*y +
      2*b + 2*y - 2*(b-1)) = 2*(q+4+y*(q+3-y)) := by
  unfold third pair
  ring

theorem crossover (b q : ℤ) :
    bridge b q - third b (q+2) = 2*(b-7-4*q) := by
  unfold bridge third pair
  ring

-- A legal transfer improves the upper form for each binary witness.
theorem transfer (a b t x y : ℤ) (order : x ≤ y) (ht : 0 ≤ t) :
    a*x+b*y ≤ (a-t)*x + (b+t)*y := by
  linarith only [mul_le_mul_of_nonneg_left order ht]

-- Recursion for the two possible choices of first bit, in edge units.
def full (r b : Nat) := (r*b*(r+b).choose r)/2

def signed : Nat → Nat → Nat → Nat → Nat
  | 0, _, _, _ => 0
  | n+1, r, b, m =>
    if r = 0 ∨ b = 0 ∨ m = 0 then 0
    else if m = (r+b).choose r then full r b
    else
      let u := (r+b-1).choose (r-1)
      let v := (r+b-1).choose r
      let a := if m ≤ u then signed n (r-1) b m
        else full (r-1) b + r*(m-u) + signed n r (b-1) (m-u)
      let z := if m ≤ v then signed n r (b-1) m
        else full r (b-1) + b*(m-v) + signed n (r-1) b (m-v)
      max a z

set_option maxHeartbeats 2000000
set_option maxRecDepth 8192
theorem signedExample : signed 12 4 8 227 = 2711 := by decide +kernel
theorem pairExample : 2520 + 16*7 + 2*(8*7/2) + 8 + 16 = (2712 : Nat) := by decide

-- Row sizes and scores, in doubled units.
def rowSize (b i : ℤ) := 2*i*b - pair i
def rowScore (b i : ℤ) := i*(b^2 + b*i - 2*b - i^2 + 2*i - 1)

theorem rowCount (b i j : ℤ) :
    rowSize b i + rowSize b j = rowSize b (i+j) + 2*i*j := by
  unfold rowSize pair
  ring

theorem rowStep (b i : ℤ) :
    rowScore b (i+1) - rowScore b i = pair (b-i) + 4*i*(b-i) := by
  unfold rowScore pair
  ring

theorem rowDifference (b i j : ℤ) :
    rowScore b (i+j) - rowScore b i - rowScore b j =
      i*j*(2*b+4-3*(i+j)) := by
  unfold rowScore
  ring

theorem localMove (u v : ℤ) :
    pair (u+1) + pair (v-1) - 2 - pair u - pair v = 2*(u-v) := by
  unfold pair
  ring

theorem capBelow (b z : ℤ) :
    rowSize b z + 3*pair z - 2*(b-1)*z = 2*z^2 := by
  unfold rowSize pair
  ring

theorem capAbove (b i z : ℤ) (hi : i ≤ z) (hz : 10*z ≤ b) (hb : 10 ≤ b) :
    rowSize b i + 3*pair z - 2*(b-1)*z ≤ 2*i^2 := by
  have h : 0 ≤ (z-i)*(2*b+1-3*(z+i)) :=
    mul_nonneg (by linarith) (by linarith)
  unfold rowSize pair
  linarith only [h]

theorem endRows (b i j z : ℤ) :
    rowScore b (i+j) - rowScore b i - rowScore b j + 4*(i+j)*(i*j+z) =
      i*j*(2*b+4+i+j) + 4*(i+j)*z := by
  rw [rowDifference]
  ring

theorem endTotal (b k p z : ℤ) (hb : 25*k ≤ b) (hk : 3 ≤ k)
    (hp : 0 ≤ p) (hz : 0 ≤ z) (hne : 0 < p+z) :
    2*b*p+2*k*z < p*(2*b+4-3*k)+(p+z)*(b-1) := by
  have h₁ : 0 ≤ p*(b+2-3*k) := mul_nonneg hp (by linarith)
  have h₂ : 0 ≤ z*(b-2-2*k) := mul_nonneg hz (by linarith)
  linarith only [h₁,h₂,hne]

#print axioms rowCount
#print axioms rowStep
#print axioms rowDifference
#print axioms localMove
#print axioms capBelow
#print axioms capAbove
#print axioms endRows
#print axioms endTotal
#print axioms small
#print axioms oneRow
#print axioms twoShort
#print axioms lastRow
#print axioms splitLong
#print axioms splitShort
#print axioms onePenalty
#print axioms atTwo
#print axioms twoPenalty
#print axioms doubleShort
#print axioms doubleLong
#print axioms matchedException
#print axioms doubleLast
#print axioms crossover
#print axioms transfer
#print axioms signedExample
#print axioms pairExample
end SignedSlice
