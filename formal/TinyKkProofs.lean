import Std
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

/- Bounded arithmetic conformance for two codecs. Not a refinement proof
   of JS/C, nor a proof of the entire language-model system. -/
def b27RoundTrip (n : Nat) : Nat :=
  (n / 9) * 9 + ((n / 3) % 3) * 3 + n % 3

theorem b27_finite :
    (List.range 27).all (fun n => b27RoundTrip n == n) = true := by decide

def t5RoundTrip (n : Nat) : Nat :=
  n % 3 + (n / 3 % 3) * 3 + (n / 9 % 3) * 9 +
  (n / 27 % 3) * 27 + (n / 81 % 3) * 81

theorem t5_finite :
    (List.range 243).all (fun n => t5RoundTrip n == n) = true := by decide
