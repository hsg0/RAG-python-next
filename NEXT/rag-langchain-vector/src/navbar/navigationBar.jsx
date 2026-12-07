"use client";

// FILE: navigationBar.jsx
// LOCATION: NEXT/rag-langchain-vector/src/navbar/navigationBar.jsx
// WHY: Gives the sunnys RAG app one navigation bar that both the public and signed-in screens can reuse.
// WHAT: Draws the glowing yellow-to-red bar, the sunglasses tab, and the Home, theme, and account menus.
// HOW: Uses React state for open menus and Redux for the color theme. Input is the menu choices for the right-side buttons. Output is the rendered bar and the open menu.
// WHEN: The public and private navbar files render this component.
// WHERE: Mounted by src/navbar/public/navbar.jsx and src/navbar/private/navbar.jsx. It dispatches the theme choice to the Redux store and does not call the backend.

import { useEffect, useId, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { setColorTheme } from "@/components/redux/state/state";

const brandMenuItems = [
  { itemName: "sunnys home", itemDetail: "Start at the front of this learning app." },
  { itemName: "How RAG works", itemDetail: "See how a document becomes an answer." },
  { itemName: "Learning steps", itemDetail: "Follow the build one piece at a time." },
];

function SunGlassesIcon() {
  return (
    <svg viewBox="0 0 64 64" className="h-9 w-9" aria-hidden="true">
      <g stroke="#7c2d12" strokeWidth="3" strokeLinecap="round">
        <path d="M32 4v8M32 52v8M4 32h8M52 32h8M12 12l6 6M46 46l6 6M52 12l-6 6M18 46l-6 6" />
      </g>
      <circle cx="32" cy="32" r="16" fill="#facc15" stroke="#7c2d12" strokeWidth="2" />
      <rect x="18" y="29" width="12" height="8" rx="3" fill="#1c1917" />
      <rect x="34" y="29" width="12" height="8" rx="3" fill="#1c1917" />
      <path d="M30 33h4" stroke="#1c1917" strokeWidth="2" />
    </svg>
  );
}

function MenuPanel({ accessibleName, menuItems, onChooseItem, selectedItemName, alignMenuToLeft }) {
  const menuPositionClass = alignMenuToLeft ? "left-0" : "right-0";
  return (
    <div
      role="menu"
      aria-label={accessibleName}
      className={`absolute ${menuPositionClass} z-40 mt-2 w-64 max-w-[calc(100vw-1.5rem)] rounded-2xl border border-orange-200 bg-stone-950 p-2 text-left text-amber-50 shadow-2xl`}
    >
      {menuItems.map((menuItem) => {
        const isSelected = menuItem.itemName === selectedItemName;
        return (
          <button
            key={menuItem.itemName}
            type="button"
            role="menuitem"
            className="block w-full rounded-xl px-3 py-2 text-left hover:bg-orange-500/20 focus:bg-orange-500/20 focus:outline-none"
            onClick={() => onChooseItem(menuItem)}
          >
            <span className="block text-sm font-semibold">
              {menuItem.itemName}
              {isSelected ? " · selected" : ""}
            </span>
            <span className="block text-xs text-amber-100/80">{menuItem.itemDetail}</span>
          </button>
        );
      })}
    </div>
  );
}

function MenuButton({ menuName, accessibleName, menuLabel, menuItems, openMenuName, onToggleMenu, onChooseItem, selectedItemName, alignMenuToLeft = false, buttonClassName }) {
  const isOpen = openMenuName === menuName;
  const menuId = useId();

  return (
    <div className="relative">
      <button
        type="button"
        className={buttonClassName || "rounded-full bg-stone-950/80 px-4 py-2 text-sm font-semibold text-amber-50 hover:bg-stone-950 focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-100"}
        aria-label={accessibleName}
        aria-expanded={isOpen}
        aria-haspopup="menu"
        aria-controls={menuId}
        onClick={() => onToggleMenu(menuName)}
      >
        {menuLabel}
      </button>
      {isOpen ? (
        <div id={menuId}>
          <MenuPanel
            accessibleName={accessibleName}
            menuItems={menuItems}
            selectedItemName={selectedItemName}
            alignMenuToLeft={alignMenuToLeft}
            onChooseItem={onChooseItem}
          />
        </div>
      ) : null}
    </div>
  );
}

export default function NavigationBar({ accountMenuLabel, accountMenuItems }) {
  const navigationRef = useRef(null);
  const dispatch = useDispatch();
  const colorTheme = useSelector((state) => state.application.colorTheme);
  const [openMenuName, setOpenMenuName] = useState("");

  const themeMenuItems = [
    { itemName: "Light", itemDetail: "Keep the page on a light background.", colorTheme: "light" },
    { itemName: "Dark", itemDetail: "Keep the page on a dark background.", colorTheme: "dark" },
    { itemName: "Match this device", itemDetail: "Follow the light or dark setting on this device.", colorTheme: "device" },
  ];
  const selectedThemeItem = themeMenuItems.find((menuItem) => menuItem.colorTheme === colorTheme);

  useEffect(() => {
    const closeMenuFromOutside = (pointerEvent) => {
      if (!navigationRef.current?.contains(pointerEvent.target)) {
        setOpenMenuName("");
      }
    };
    const closeMenuFromKeyboard = (keyboardEvent) => {
      if (keyboardEvent.key === "Escape") {
        setOpenMenuName("");
      }
    };
    document.addEventListener("pointerdown", closeMenuFromOutside);
    document.addEventListener("keydown", closeMenuFromKeyboard);
    return () => {
      document.removeEventListener("pointerdown", closeMenuFromOutside);
      document.removeEventListener("keydown", closeMenuFromKeyboard);
    };
  }, []);

  function toggleMenu(menuName) {
    setOpenMenuName((currentMenuName) => (currentMenuName === menuName ? "" : menuName));
  }

  function chooseTheme(menuItem) {
    dispatch(setColorTheme(menuItem.colorTheme));
    setOpenMenuName("");
  }

  function choosePlainMenuItem() {
    setOpenMenuName("");
  }

  return (
    <header
      ref={navigationRef}
      className="sticky top-0 z-30 bg-linear-to-r from-amber-300 via-orange-500 to-red-600 px-3 py-3 shadow-[0_10px_35px_rgba(220,50,20,0.55)]"
    >
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3" aria-label="sunnys">
        <MenuButton
          menuName="brand"
          accessibleName="sunnys"
          menuLabel={<span className="flex items-center gap-2"><SunGlassesIcon /><span className="text-base">sunnys</span></span>}
          menuItems={brandMenuItems}
          openMenuName={openMenuName}
          onToggleMenu={toggleMenu}
          onChooseItem={choosePlainMenuItem}
          alignMenuToLeft
          buttonClassName="flex items-center rounded-2xl bg-stone-950/80 px-2 py-1 text-sm font-semibold text-amber-50 hover:bg-stone-950 focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-100"
        />
        <div className="flex flex-wrap items-center gap-2">
          <MenuButton
            menuName="home"
            accessibleName="Home"
            menuLabel="Home"
            menuItems={[
              { itemName: "Documents", itemDetail: "Open the files this app can search." },
              { itemName: "Ask a question", itemDetail: "Ask something about those documents." },
              { itemName: "Sources", itemDetail: "See which passage supported an answer." },
            ]}
            openMenuName={openMenuName}
            onToggleMenu={toggleMenu}
            onChooseItem={choosePlainMenuItem}
          />
          <MenuButton
            menuName="theme"
            accessibleName="Dark theme"
            menuLabel="Dark theme"
            menuItems={themeMenuItems}
            selectedItemName={selectedThemeItem?.itemName}
            openMenuName={openMenuName}
            onToggleMenu={toggleMenu}
            onChooseItem={chooseTheme}
          />
          <MenuButton
            menuName="account"
            accessibleName={accountMenuLabel}
            menuLabel={accountMenuLabel}
            menuItems={accountMenuItems}
            openMenuName={openMenuName}
            onToggleMenu={toggleMenu}
            onChooseItem={choosePlainMenuItem}
          />
        </div>
      </nav>
    </header>
  );
}
