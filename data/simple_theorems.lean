theorem add_comm_int (a b : Int) : a + b = b + a := by sorry

theorem zero_add_nat (n : Nat) : 0 + n = n := by sorry

theorem add_zero_nat (n : Nat) : n + 0 = n := by sorry

theorem add_assoc_int (a b c : Int) : a + b + c = a + (b + c) := by sorry

theorem inter_comm_set {α : Type _} (A B : Set α) : A ∩ B = B ∩ A := by sorry

theorem union_empty_set {α : Type _} (A : Set α) : A ∪ (∅ : Set α) = A := by sorry

theorem length_append {α : Type _} (xs ys : List α) :
    (xs ++ ys).length = xs.length + ys.length := by sorry

theorem reverse_reverse {α : Type _} (xs : List α) :
    xs.reverse.reverse = xs := by sorry

theorem le_antisymm_int {a b : Int} (h₁ : a ≤ b) (h₂ : b ≤ a) : a = b := by sorry

theorem subset_refl_set {α : Type _} (A : Set α) : A ⊆ A := by sorry
