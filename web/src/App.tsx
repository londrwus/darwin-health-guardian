import { Navigate, Route, Routes } from "react-router-dom";
import { useSession } from "./store/useSession";
import AppShell from "./components/AppShell";
import CallOverlay from "./components/CallOverlay";
import Welcome from "./screens/Welcome";
import SignUp from "./screens/SignUp";
import Connect from "./screens/Connect";
import Today from "./screens/Today";
import Timeline from "./screens/Timeline";
import Plan from "./screens/Plan";
import Calls from "./screens/Calls";
import Profile from "./screens/Profile";

export default function App() {
  const onboarded = useSession((s) => s.onboarded);
  const userId = useSession((s) => s.userId);
  const home = onboarded && userId ? "/today" : "/welcome";

  return (
    <>
      <CallOverlay />
      <Routes>
      <Route path="/welcome" element={<Welcome />} />
      <Route path="/signup" element={<SignUp />} />
      <Route element={<AppShell />}>
        <Route path="/connect" element={<Connect />} />
        <Route path="/today" element={<Today />} />
        <Route path="/timeline" element={<Timeline />} />
        <Route path="/plan" element={<Plan />} />
        <Route path="/calls" element={<Calls />} />
        <Route path="/profile" element={<Profile />} />
      </Route>
        <Route path="*" element={<Navigate to={home} replace />} />
      </Routes>
    </>
  );
}
