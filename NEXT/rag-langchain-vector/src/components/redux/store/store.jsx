"use client";

// FILE: store.jsx
// LOCATION: NEXT/rag-langchain-vector/src/components/redux/store/store.jsx
// WHY: Gives the React app one Redux store and applies the saved color theme to the whole site.
// WHAT: Combines the application reducer, remembers the theme in local storage, and wraps the page in the React Redux provider.
// HOW: Uses configureStore and Provider. Input is the application reducer and the child elements. Output is the store, the saved theme, and the provider component.
// WHEN: The root layout renders ReduxProvider around every page.
// WHERE: Imported by src/app/layout.js. It reads the reducer from src/components/redux/state/state.jsx and writes the dark class on the document.

import { useEffect } from "react";
import { configureStore } from "@reduxjs/toolkit";
import { Provider, useDispatch, useSelector } from "react-redux";
import applicationReducer, { allowedColorThemes, setColorTheme, themeStorageKey } from "../state/state";

function rememberColorTheme(storeApi) {
  return (next) => (action) => {
    const result = next(action);
    if (action.type === "application/setColorTheme" && typeof window !== "undefined") {
      window.localStorage.setItem(themeStorageKey, storeApi.getState().application.colorTheme);
    }
    return result;
  };
}

export const store = configureStore({
  reducer: {
    application: applicationReducer,
  },
  middleware: (getDefaultMiddleware) => getDefaultMiddleware().concat(rememberColorTheme),
});

function applyColorTheme(colorTheme) {
  const systemPrefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const shouldUseDarkTheme = colorTheme === "dark" || (colorTheme === "device" && systemPrefersDark);
  document.documentElement.classList.toggle("dark", shouldUseDarkTheme);
  document.documentElement.style.colorScheme = shouldUseDarkTheme ? "dark" : "light";
}

function ThemePreference() {
  const colorTheme = useSelector((state) => state.application.colorTheme);
  const dispatch = useDispatch();

  // Read the saved choice after the page loads so the server and browser start from the same state.
  useEffect(() => {
    const savedColorTheme = window.localStorage.getItem(themeStorageKey);
    if (allowedColorThemes.includes(savedColorTheme)) {
      dispatch(setColorTheme(savedColorTheme));
    }
  }, [dispatch]);

  // The class sits on the document, so every page uses the same theme.
  useEffect(() => {
    applyColorTheme(colorTheme);
  }, [colorTheme]);

  useEffect(() => {
    const colorSchemeQuery = window.matchMedia("(prefers-color-scheme: dark)");
    const followDeviceTheme = () => {
      if (colorTheme === "device") {
        applyColorTheme("device");
      }
    };
    colorSchemeQuery.addEventListener("change", followDeviceTheme);
    return () => colorSchemeQuery.removeEventListener("change", followDeviceTheme);
  }, [colorTheme]);

  return null;
}

export default function ReduxProvider({ children }) {
  return (
    <Provider store={store}>
      <ThemePreference />
      {children}
    </Provider>
  );
}
