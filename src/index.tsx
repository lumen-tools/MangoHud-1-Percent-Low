import { ButtonItem, Navigation, PanelSection, PanelSectionRow, ToggleField, staticClasses } from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaTachometerAlt } from "react-icons/fa";

const getEnabled = callable<[], boolean>("get_enabled");
const setEnabled = callable<[enabled: boolean], boolean>("set_enabled");
const resetOnePct = callable<[], boolean>("reset");

// Seconds between pressing "Reset 1% low" and the reset. The menu closes at
// once; the wait keeps the menu and its closing out of the new 1% low.
const COUNTDOWN = 3;

// The countdown lives here, outside the panel, so it keeps running after the
// Quick Access Menu is closed.
let remaining = 0;
let timer: ReturnType<typeof setInterval> | undefined;
const listeners = new Set<(n: number) => void>();

function setRemaining(n: number) {
  remaining = n;
  listeners.forEach((l) => l(n));
}

function startReset() {
  if (timer) return;
  setRemaining(COUNTDOWN);
  Navigation.CloseSideMenus();
  timer = setInterval(async () => {
    if (remaining > 1) {
      setRemaining(remaining - 1);
      return;
    }
    clearInterval(timer);
    timer = undefined;
    setRemaining(0);
    const ok = await resetOnePct().catch(() => false);
    toaster.toast(ok ? { title: "1% Low reset", body: "" } : { title: "1% Low reset failed", body: "" });
  }, 1000);
}

function Content() {
  const [enabled, setState] = useState<boolean | null>(null);
  const [count, setCount] = useState(remaining);

  useEffect(() => {
    getEnabled().then(setState).catch(() => setState(false));
    listeners.add(setCount);
    return () => {
      listeners.delete(setCount);
    };
  }, []);

  const onChange = async (value: boolean) => {
    setState(value);
    const ok = await setEnabled(value).catch(() => false);
    if (!ok)
      toaster.toast({ title: "MangoHud 1% Low", body: "Could not change the MangoHud presets." });
  };

  return (
    <PanelSection>
      <PanelSectionRow>
        <ToggleField
          label="Show 1% low"
          description="Adds the 1% low frame rate to the performance overlay levels 2, 3 and 4."
          checked={enabled ?? false}
          disabled={enabled === null}
          onChange={onChange}
        />
      </PanelSectionRow>
      <PanelSectionRow>
        <ButtonItem
          layout="below"
          description={`Closes the menu and starts the 1% low over after ${COUNTDOWN} seconds. Keyboard: Right Shift + F9.`}
          disabled={count > 0}
          onClick={startReset}
        >
          {count > 0 ? `Reset in ${count}…` : "Reset 1% low"}
        </ButtonItem>
      </PanelSectionRow>
    </PanelSection>
  );
}

export default definePlugin(() => ({
  name: "MangoHud 1% Low",
  titleView: <div className={staticClasses.Title}>MangoHud 1% Low</div>,
  content: <Content />,
  icon: <FaTachometerAlt />,
  onDismount() {
    if (timer) clearInterval(timer);
    timer = undefined;
  },
}));
