"use client";

// FILE: navbar.jsx
// LOCATION: NEXT/rag-langchain-vector/src/navbar/private/navbar.jsx
// WHY: Shows the same sunnys navigation bar after a person has signed in.
// WHAT: Renders the shared bar with Home, Dark theme, and Account menus.
// HOW: Passes the signed-in account menu into NavigationBar. No backend call is made.
// WHEN: Use this in place of the public navbar on screens that require an account.
// WHERE: Not mounted yet. A future signed-in layout can import it.

import NavigationBar from "../navigationBar";

const accountMenuItems = [
  { itemName: "My documents", itemDetail: "Open the documents saved for this account." },
  { itemName: "Profile", itemDetail: "Review the name and settings for this account." },
  { itemName: "Sign out", itemDetail: "Leave this account on this device." },
];

export default function PrivateNavbar() {
  return <NavigationBar accountMenuLabel="Account" accountMenuItems={accountMenuItems} />;
}
