"use client";

// FILE: navbar.jsx
// LOCATION: NEXT/rag-langchain-vector/src/navbar/public/navbar.jsx
// WHY: Shows the sunnys navigation bar before a person has signed in.
// WHAT: Renders the shared bar with Home, Dark theme, and Login menus.
// HOW: Passes the public account menu into NavigationBar. No backend call is made.
// WHEN: The root layout renders this while the app has no signed-in area yet.
// WHERE: Imported by src/app/layout.js. The menu choices stay in this file.

import NavigationBar from "../navigationBar";

const loginMenuItems = [
  { itemName: "Sign in", itemDetail: "Use an account that already exists." },
  { itemName: "Create account", itemDetail: "Start a new sunnys account." },
  { itemName: "Continue as guest", itemDetail: "Look around without signing in." },
];

export default function PublicNavbar() {
  return <NavigationBar accountMenuLabel="Login" accountMenuItems={loginMenuItems} />;
}
