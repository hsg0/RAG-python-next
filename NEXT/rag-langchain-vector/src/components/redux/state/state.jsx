"use client";

// FILE: state.jsx
// LOCATION: NEXT/rag-langchain-vector/src/components/redux/state/state.jsx
// WHY: Holds the shared application values, including the color theme the person chose.
// WHAT: Creates the Redux Toolkit slice for the welcome text and the saved theme preference.
// HOW: Uses createSlice from Redux Toolkit. Input is the initial state object. Output is the reducer and actions.
// WHEN: The store imports this reducer while the app is starting.
// WHERE: Used by src/components/redux/store/store.jsx. The home page and navigation bar read the values. No backend call is made.

import { createSlice } from "@reduxjs/toolkit";

export const themeStorageKey = "sunnysColorTheme";
export const allowedColorThemes = ["light", "dark", "device"];

const initialApplicationState = {
  welcomeTitle: "sunnys RAG",
  welcomeMessage: "Add a document, then ask a question about it.",
  // "device" follows the light or dark setting on this computer until the person chooses otherwise.
  colorTheme: "device",
};

const applicationSlice = createSlice({
  name: "application",
  initialState: initialApplicationState,
  reducers: {
    setWelcomeMessage(currentState, action) {
      currentState.welcomeMessage = action.payload;
    },
    setColorTheme(currentState, action) {
      if (allowedColorThemes.includes(action.payload)) {
        currentState.colorTheme = action.payload;
      }
    },
  },
});

export const { setWelcomeMessage, setColorTheme } = applicationSlice.actions;
export default applicationSlice.reducer;
