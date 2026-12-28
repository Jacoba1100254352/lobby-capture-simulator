package lobbycapture.simulation;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/** Money is debited gross. Only the balance after setup reaches channels. */
final class SpendingAudit {
	private final MessageDigest payments = digest();
	private final ByteBuffer slot = ByteBuffer.allocate(20);
	double opening, clients, performance, requested, blocked, gross, setup, residual, reroutedGross;
	int ordinaryPayments, reroutes, unsatisfied;

	static MessageDigest digest() {
		try {
			return MessageDigest.getInstance("SHA-256");
		} catch (NoSuchAlgorithmException e) {
			throw new IllegalStateException(e);
		}
	}

	void payment(int tick, String id, double intended, double paid) {
		if (!(paid >= 0 && intended >= paid)) throw new IllegalStateException("Invalid payment");
		payments.update(id.getBytes(StandardCharsets.UTF_8));
		payments.update(slot.clear().putInt(tick).putDouble(intended).putDouble(paid).array());
		requested += intended;
		gross += paid;
		blocked += intended - paid;
		if (paid < intended) unsatisfied++;
	}

	void verify(double closing, double allocated) {
		close(opening + clients + performance, gross + closing);
		close(requested, gross + blocked);
		close(gross, allocated + setup + residual);
	}

	String signature() {
		return HexFormat.of().formatHex(payments.digest());
	}

	static void close(double a, double b) {
		if (!(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a)))) {
			throw new IllegalStateException("Budget failed to reconcile " + a + " vs " + b);
		}
	}
}
