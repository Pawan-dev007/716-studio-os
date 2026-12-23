import { useEffect } from 'react';
import Header from './components/Header';
import Hero from './components/Hero';
import Ribbon from './components/Ribbon';
import About from './components/About';
import Conveyor from './components/Conveyor';
import Menu from './components/Menu';
import Delivery from './components/Delivery';
import Reviews from './components/Reviews';
import Visit from './components/Visit';
import Faq from './components/Faq';
import Order from './components/Order';
import Footer from './components/Footer';
import Cart from './components/Cart';
import DemoLabel from './components/DemoLabel';
import { DATA } from './content';
import { boot } from './motion/boot';

/* The page, top to bottom. Blocks are <section data-block>, transitions <div data-transition>. The markup is React;
   the motion (GSAP, ScrollTrigger, Lenis) attaches once to the rendered page, see src/motion/boot.ts. */
export default function App() {
  useEffect(() => boot(), []);
  return (
    <>
      <Header />
      <main className="page" id="top">
        <Hero />
        <Ribbon />
        <About />
        <Conveyor />
        <Menu />
        <Delivery />
        {DATA.reviews.items.length > 0 && <Reviews />}
        <Visit />
        <Faq />
        <Order />
      </main>
      <Footer />
      <Cart />
      <DemoLabel />
    </>
  );
}
