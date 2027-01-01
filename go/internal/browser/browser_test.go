package browser

import (
	"os"
	"testing"

	"github.com/playwright-community/playwright-go"
)

func TestEnsureHomeDirFallbackWhenHOMEUnset(t *testing.T) {
	tmpHome := t.TempDir()
	t.Setenv("HOME", "")
	t.Setenv("HWCLOUD_HOME", tmpHome)
	t.Setenv("PLAYWRIGHT_DRIVER_PATH", "")

	ensureHomeDir()

	if got := os.Getenv("HOME"); got != tmpHome {
		t.Fatalf("expected HOME to fall back to HWCLOUD_HOME (%q), got %q", tmpHome, got)
	}
	if _, err := playwright.NewDriver(&playwright.RunOptions{}); err != nil {
		t.Fatalf("playwright.NewDriver failed after ensureHomeDir fallback: %v", err)
	}
}

func TestEnsureHomeDirPreservesExistingHOME(t *testing.T) {
	existing := t.TempDir()
	other := t.TempDir()
	t.Setenv("HOME", existing)
	t.Setenv("HWCLOUD_HOME", other)

	ensureHomeDir()

	if got := os.Getenv("HOME"); got != existing {
		t.Fatalf("expected existing HOME %q to be preserved, got %q", existing, got)
	}
}
