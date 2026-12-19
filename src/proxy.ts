// Proxy de Next 16 (ancien middleware) : aiguille / vers le français et /en vers l'anglais (next-intl).
// Les fichiers statiques (modèles, décodeurs, images, sons, polices) et les pages de développement n'y passent pas.
import createMiddleware from 'next-intl/middleware'

import { routing } from './i18n/routing'

export default createMiddleware(routing)

export const config = {
  matcher: ['/((?!_next|_vercel|dev/|models|basis|draco|fonts|images|audio|.*\\..*).*)'],
}
