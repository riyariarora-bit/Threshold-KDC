"""Run a local 3-of-5 demonstration."""
from .shamir import split_secret
from .reconstruct import reconstruct_secret

PRIME = 2**127 - 1
THRESHOLD = 3
CONTROLLERS = 5


def run_demo():
    master_secret = 98765432101234567890
    shares = split_secret(master_secret, CONTROLLERS, THRESHOLD, PRIME)
    print(f"Created {CONTROLLERS} shares; {THRESHOLD} are required.")
    for controller_id, share in enumerate(shares, start=1):
        print(f"Controller {controller_id}: share issued")
    recovered = reconstruct_secret([shares[0], shares[2], shares[4]], THRESHOLD, PRIME)
    print("Reconstruction successful:", recovered == master_secret)


if __name__ == "__main__":
    run_demo()
