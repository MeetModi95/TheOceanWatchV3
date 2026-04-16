import { createContext, useContext, useState } from "react";

const StationContext = createContext();

export function StationProvider({ children }) {
  const [stationId, setStationId] = useState(null);

  return (
    <StationContext.Provider value={{ stationId, setStationId }}>
      {children}
    </StationContext.Provider>
  );
}

export function useStation() {
  return useContext(StationContext);
}