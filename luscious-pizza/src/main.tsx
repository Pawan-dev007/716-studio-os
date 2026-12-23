import { createRoot } from 'react-dom/client';
import App from './App';
import './styles/fonts.css';
import './styles/base.css';
import './styles/header.css';
import './styles/hero.css';
import './styles/ribbon.css';
import './styles/about.css';
import './styles/conveyor.css';
import './styles/menu.css';
import './styles/delivery.css';
import './styles/reviews.css';
import './styles/visit.css';
import './styles/faq.css';
import './styles/order.css';
import './styles/footer.css';
import './styles/cart.css';
import './styles/demo.css';

// No StrictMode: the motion attaches to the rendered page once, as the original script did.
createRoot(document.getElementById('root')!).render(<App />);
