import React from "react";

function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="app-footer">
      <p>&copy; {currentYear} SASENS IA. Projeto academico evoluido para portfolio profissional.</p>
    </footer>
  );
}

export default Footer;
