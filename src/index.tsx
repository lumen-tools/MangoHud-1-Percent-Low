import { PanelSection, PanelSectionRow, ToggleField, staticClasses } from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaTachometerAlt } from "react-icons/fa";

const getEnabled = callable<[], boolean>("get_enabled");
const setEnabled = callable<[enabled: boolean], boolean>("set_enabled");

function Content() {
  const [enabled, setState] = useState<boolean | null>(null);

  useEffect(() => {
    getEnabled().then(setState).catch(() => setState(false));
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
    </PanelSection>
  );
}

export default definePlugin(() => ({
  name: "MangoHud 1% Low",
  titleView: <div className={staticClasses.Title}>MangoHud 1% Low</div>,
  content: <Content />,
  icon: <FaTachometerAlt />,
}));
