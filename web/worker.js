/* Entry of the site on Cloudflare Workers.
   A request for one of the relays is passed to its file under functions/api, when it comes with the
   method of that relay; every other request is answered with the files of the build. The two relays
   of the second opinion, to the model and to the columns of the tables that are sent to it, answer
   only while the switch of web/features.json turns the second opinion on. Otherwise they answer 404
   and call nobody. The switch is read when the Worker is built and travels inside it. */

import features from "./features.json" with { type: "json" };
import { onRequestGet as answerFields } from "./functions/api/fields.js";
import { onRequestPost } from "./functions/api/reading.js";
import { onRequestGet } from "./functions/api/record.js";

const CATALOGUE_RELAYS = [
  ["/api/record", { method: "GET", answer: onRequestGet }],      // catalogue of the portal
];
const SECOND_OPINION_RELAYS = [
  ["/api/fields", { method: "GET", answer: answerFields }],      // columns of the tables in the DataStore of the portal
  ["/api/reading", { method: "POST", answer: onRequestPost }],   // model of the second reading
];

/* The entry of the site for a set of switches. A switch that is not exactly true is off. */
export function siteWorker(switches) {
  const secondOpinion = switches?.second_opinion === true;
  const relays = new Map(secondOpinion ? [...CATALOGUE_RELAYS, ...SECOND_OPINION_RELAYS] : CATALOGUE_RELAYS);
  const closed = new Set(secondOpinion ? [] : SECOND_OPINION_RELAYS.map(([path]) => path));
  return {
    async fetch(request, env) {
      const path = new URL(request.url).pathname;
      if (closed.has(path)) {
        return new Response(null, { status: 404 });
      }
      const relay = relays.get(path);
      if (!relay) {
        return env.ASSETS.fetch(request);
      }
      if (request.method !== relay.method) {
        return new Response(null, { status: 405, headers: { Allow: relay.method } });
      }
      return relay.answer({ request, env });
    },
  };
}

export default siteWorker(features);
