import Std

namespace RepeatChoice

/-- a and b count rows with possible losses of two and one, respectively. -/
def loss (a b k : Nat) : Nat := 2 * min a k + min b (k - a)

/-- Pairing keeps each signed gain in {-1,0,1}. -/
theorem row (p s p' s' : Int)
    (hp : 0 ≤ p ∧ p ≤ 1) (hs : 0 ≤ s ∧ s ≤ 1)
    (hp' : 0 ≤ p' ∧ p' ≤ 1) (hs' : 0 ≤ s' ∧ s' ≤ 1) :
    (p-s)-(p'-s') ≤ 2 := by omega

theorem capacity (a b k : Nat) :
    min a k ≤ a ∧ min b (k-a) ≤ b ∧ min a k + min b (k-a) ≤ k := by omega

theorem optimal (a b k u v : Nat) (hu : u ≤ a) (hv : v ≤ b) (hk : u + v ≤ k) :
    2*u+v ≤ loss a b k := by unfold loss; omega

theorem attainable (a b k : Nat) :
    ∃ u v, u ≤ a ∧ v ≤ b ∧ u+v ≤ k ∧ 2*u+v = loss a b k :=
  ⟨min a k,min b (k-a),(capacity a b k).1,(capacity a b k).2.1,
    (capacity a b k).2.2,rfl⟩

theorem erase_iff (a b k d : Nat) :
    (∃ u v, u ≤ a ∧ v ≤ b ∧ u + v ≤ k ∧ d ≤ 2*u+v) ↔ d ≤ loss a b k := by
  constructor
  · rintro ⟨u,v,hu,hv,hk,h⟩
    exact Nat.le_trans h (optimal a b k u v hu hv hk)
  · intro h
    obtain ⟨u,v,ha,hb,hk,he⟩ := attainable a b k
    exact ⟨u,v,ha,hb,hk,he.symm ▸ h⟩

theorem impossible (a b d : Nat) : (∀ k, loss a b k < d) ↔ 2*a+b < d := by
  constructor
  · intro h
    specialize h (a+b)
    unfold loss at h; omega
  · intro h k
    unfold loss; omega

theorem threshold (a b d k : Nat) (h : d ≤ 2*a+b) :
    d ≤ loss a b k ↔ (if d ≤ 2*a then (d+1)/2 else d-a) ≤ k := by
  unfold loss; split <;> omega

end RepeatChoice
